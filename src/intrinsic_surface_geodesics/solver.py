"""A deterministic Dijkstra baseline, not a continuous surface-geodesic solver.

Distances are Euclidean edge lengths summed in binary64. A connected mesh-edge
path is an admissible surface path, hence an upper bound on the continuous
piecewise-flat surface distance. These are numerical bounds, not certified
floating-point intervals or a bound on distance on an unknown physical surface.
"""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import heapq
import json
import math

MAX_REQUEST_BYTES = 128 * 1024
MAX_VERTICES = 256
MAX_TRIANGLES = 512
CLAIM_SCOPE = "edge_constrained_upper_bound_on_declared_piecewise_flat_mesh"
BUDGET = {"discretization": "not_estimated", "scan_noise": "not_established", "calibration": "not_established"}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def digest(value):
    return "sha256:" + sha256(canonical(value)).hexdigest()


def mesh_digest(mesh):
    """Identity of coordinates, topology and declarations, excluding its own field."""
    return digest({key: value for key, value in mesh.items() if key != "mesh_digest"})


def _keys(value, fields, label):
    if type(value) is not dict or set(value) != set(fields):
        raise ValueError(label + ": unexpected or missing fields")


def _text(value, label):
    if type(value) is not str or not value.strip() or len(value) > 512:
        raise ValueError(label + ": require a nonempty string of at most 512 characters")


def _number(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(label + ": require a finite number, not a boolean")
    return float(value)


def _components(adjacency):
    labels = [-1] * len(adjacency)
    count = 0
    for vertex in range(len(adjacency)):
        if labels[vertex] >= 0:
            continue
        labels[vertex] = count
        pending = [vertex]
        while pending:
            for neighbor in adjacency[pending.pop()]:
                if labels[neighbor] < 0:
                    labels[neighbor] = count
                    pending.append(neighbor)
        count += 1
    return count, labels


def _geometry(mesh, minimum_quality):
    vertices = [tuple(map(float, point)) for point in mesh["vertices"]]
    if len(set(vertices)) != len(vertices):
        raise ValueError("mesh quality: coincident vertices are unsupported; no silent welding")
    adjacency = [dict() for _ in vertices]
    links = [dict() for _ in vertices]
    edges, seen, qualities = {}, set(), []
    for triangle in mesh["triangles"]:
        key = tuple(sorted(triangle))
        if key in seen:
            raise ValueError("mesh quality: duplicate triangle")
        seen.add(key)
        a, b, c = (vertices[index] for index in triangle)
        # Decide exact degeneracy before normalized binary64 arithmetic: scaling
        # can turn an exactly zero cross product into a tiny nonzero residual.
        # Fractions represent the retained binary64 coordinates exactly; the
        # bounded request keeps this predicate's arithmetic finite and small.
        exact_u = [Fraction.from_float(b[i]) - Fraction.from_float(a[i]) for i in range(3)]
        exact_v = [Fraction.from_float(c[i]) - Fraction.from_float(a[i]) for i in range(3)]
        if all(exact_u[i] * exact_v[j] == exact_u[j] * exact_v[i]
               for i, j in ((0, 1), (0, 2), (1, 2))):
            raise ValueError("mesh quality: degenerate triangle")
        lengths = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
        longest = max(lengths)
        if min(lengths) <= 0:
            raise ValueError("mesh quality: zero-length edge")
        # Normalize before crossing: the quality is dimensionless and avoids
        # squaring very large or very small coordinate scales.
        u = [(b[i] - a[i]) / longest for i in range(3)]
        v = [(c[i] - a[i]) / longest for i in range(3)]
        cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        quality = math.hypot(*cross)  # twice area divided by longest edge squared
        if quality <= minimum_quality:
            raise ValueError("mesh quality: degenerate or below-threshold triangle")
        qualities.append(quality)
        for i, j in ((triangle[0], triangle[1]), (triangle[1], triangle[2]), (triangle[2], triangle[0])):
            edge = tuple(sorted((i, j)))
            edges.setdefault(edge, []).append((i, j))
            weight = math.dist(vertices[i], vertices[j])
            adjacency[i][j] = adjacency[j][i] = weight
        for position, vertex in enumerate(triangle):
            x, y = triangle[(position+1) % 3], triangle[(position+2) % 3]
            links[vertex].setdefault(x, set()).add(y)
            links[vertex].setdefault(y, set()).add(x)
    if any(len(incident) > 2 for incident in edges.values()):
        raise ValueError("mesh quality: nonmanifold edge")
    if any(not neighbors for neighbors in adjacency):
        raise ValueError("mesh quality: isolated vertices do not belong to the supported triangle surface")
    for link in links:
        pending, reached = [min(link)], set()
        while pending:
            vertex = pending.pop()
            if vertex not in reached:
                reached.add(vertex)
                pending.extend(link[vertex] - reached)
        degrees = [len(neighbors) for neighbors in link.values()]
        if len(reached) != len(link) or any(degree not in (1, 2) for degree in degrees) or degrees.count(1) not in (0, 2):
            raise ValueError("mesh quality: nonmanifold vertex link")
    component_count, component_labels = _components(adjacency)
    boundary_count = sum(len(incident) == 1 for incident in edges.values())
    orientation_conflicts = sum(len(incident) == 2 and incident[0] == incident[1] for incident in edges.values())
    quality = {
        "vertex_count": len(vertices), "triangle_count": len(mesh["triangles"]), "edge_count": len(edges),
        "component_count": component_count, "vertex_components": component_labels,
        "boundary_edge_count": boundary_count, "orientation_conflict_count": orientation_conflicts,
        "minimum_triangle_quality": min(qualities), "triangle_quality_definition": "twice_area_over_longest_edge_squared",
        "degenerate_triangle_count": 0, "duplicate_triangle_count": 0, "coincident_vertex_count": 0,
        "nonmanifold_edge_count": 0, "nonmanifold_vertex_count": 0, "isolated_vertex_count": 0,
        "self_intersections": "not_checked", "repair": "not_performed",
        "flags": (["boundary"] if boundary_count else []) + (["disconnected"] if component_count > 1 else [])
                 + (["inconsistent_face_orientation"] if orientation_conflicts else []),
    }
    return vertices, adjacency, quality


def validate_request(request):
    """Validate the supported mesh profile and return a deep, unnormalized copy."""
    try:
        if len(canonical(request)) > MAX_REQUEST_BYTES:
            raise ValueError("request exceeds 128 KiB budget")
        _keys(request, {"schema", "mesh", "source_vertex", "target_vertex", "settings", "tolerance_budget"}, "request")
        if request["schema"] != "isgt.edge-geodesic-request.v1":
            raise ValueError("unsupported request schema")
        mesh = request["mesh"]
        _keys(mesh, {"vertices", "triangles", "units", "coordinate_frame", "provenance", "mesh_digest"}, "mesh")
        vertices, triangles = mesh["vertices"], mesh["triangles"]
        if type(vertices) is not list or not 3 <= len(vertices) <= MAX_VERTICES:
            raise ValueError("mesh requires 3..256 vertices")
        for vertex in vertices:
            if type(vertex) is not list or len(vertex) != 3:
                raise ValueError("each vertex requires three coordinates")
            if any(abs(_number(value, "coordinate")) > 1e6 for value in vertex):
                raise ValueError("coordinate magnitude exceeds 1e6 declared length units")
        if type(triangles) is not list or not 1 <= len(triangles) <= MAX_TRIANGLES:
            raise ValueError("mesh requires 1..512 triangles")
        for triangle in triangles:
            if type(triangle) is not list or len(triangle) != 3 or any(type(index) is not int or not 0 <= index < len(vertices) for index in triangle):
                raise ValueError("triangle indices must be three bounded integers")
            if len(set(triangle)) != 3:
                raise ValueError("mesh quality: repeated vertex in triangle")
        for key in ("source_vertex", "target_vertex"):
            if type(request[key]) is not int or not 0 <= request[key] < len(vertices):
                raise ValueError(key + ": require an existing integer vertex index")
        if mesh["units"] not in ("m", "mm", "normalized_length"):
            raise ValueError("unsupported declared length unit")
        _text(mesh["coordinate_frame"], "coordinate frame")
        _keys(mesh["provenance"], {"source", "preprocessing"}, "mesh provenance")
        _text(mesh["provenance"]["source"], "mesh source")
        preprocessing = mesh["provenance"]["preprocessing"]
        if type(preprocessing) is not list or len(preprocessing) > 32:
            raise ValueError("preprocessing must be an explicit list of at most 32 descriptions")
        for operation in preprocessing:
            _text(operation, "preprocessing description")
        if mesh["mesh_digest"] != mesh_digest(mesh):
            raise ValueError("mesh digest differs from coordinates, topology or provenance")
        settings = request["settings"]
        _keys(settings, {"algorithm", "minimum_triangle_quality", "distance_absolute_tolerance"}, "settings")
        if settings["algorithm"] != "edge_dijkstra":
            raise ValueError("only edge_dijkstra is implemented")
        threshold = _number(settings["minimum_triangle_quality"], "triangle quality threshold")
        tolerance = _number(settings["distance_absolute_tolerance"], "distance tolerance")
        if not 0 <= threshold <= .01 or not 0 <= tolerance <= .001:
            raise ValueError("require quality threshold in [0,.01] and distance tolerance in [0,.001]")
        if canonical(request["tolerance_budget"]) != canonical(BUDGET):
            raise ValueError("discretization, scan noise and calibration cannot acquire unsupported uncertainty claims")
        _geometry(mesh, threshold)
        return deepcopy(request)
    except (TypeError, OverflowError, RecursionError, UnicodeError) as exc:
        raise ValueError("malformed bounded JSON request") from exc


def run(request):
    request = validate_request(request)
    vertices, adjacency, quality = _geometry(request["mesh"], request["settings"]["minimum_triangle_quality"])
    source, target = request["source_vertex"], request["target_vertex"]
    distances, predecessors = [math.inf] * len(vertices), [None] * len(vertices)
    distances[source] = 0.0
    pending = [(0.0, source)]
    while pending:
        distance, vertex = heapq.heappop(pending)
        if distance != distances[vertex]:
            continue
        for neighbor in sorted(adjacency[vertex]):
            candidate = distance + adjacency[vertex][neighbor]
            if candidate < distances[neighbor]:
                distances[neighbor], predecessors[neighbor] = candidate, vertex
                heapq.heappush(pending, (candidate, neighbor))
    reachable = math.isfinite(distances[target])
    path = []
    if reachable:
        vertex = target
        while vertex is not None:
            path.append(vertex)
            vertex = predecessors[vertex]
        path.reverse()
    lower = [math.dist(vertices[source], point) for point in vertices]
    residual = max([0.0] + [bound-distance for bound, distance in zip(lower, distances) if math.isfinite(distance)])
    if residual > request["settings"]["distance_absolute_tolerance"]:
        raise ValueError("floating-point lower-bound residual exceeds declared numerical tolerance")
    upper = distances[target] if reachable else None
    result = {
        "schema": "isgt.edge-geodesic-result.v1", "algorithm": "edge_dijkstra.v1", "claim_scope": CLAIM_SCOPE,
        "request": request, "request_digest": digest(request), "mesh_digest": request["mesh"]["mesh_digest"],
        "mesh_quality": quality,
        "solution": {"source_vertex": source, "target_vertex": target, "vertex_distances": [d if math.isfinite(d) else None for d in distances],
                     "target_path": path, "target_distance": upper, "reachable": reachable},
        "bounds": {"euclidean_lower_bounds": lower, "target_lower_bound": lower[target], "target_upper_bound": upper,
                   "target_gap": max(0.0, upper-lower[target]) if reachable else None,
                   "triangle_inequality_residual_max": residual, "roundoff_certification": "not_established"},
        "tolerance_budget": deepcopy(request["tolerance_budget"]),
        "authority": {"physical_accuracy": "not_established", "calibration": "not_performed", "state_estimation": "not_performed",
                      "continuous_surface_solver": "not_implemented"},
    }
    result["artifact_digest"] = digest(result)
    return result
