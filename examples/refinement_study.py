"""Reproduce two finite planar studies; neither establishes general convergence."""
from copy import deepcopy
import json
from pathlib import Path

from intrinsic_surface_geodesics import digest, mesh_digest, run


def grid_request(subdivisions):
    request = json.loads((Path(__file__).parent / "request.json").read_bytes())
    n = subdivisions
    mesh = request["mesh"]
    mesh["vertices"] = [[x/n, y/n, 0.0] for y in range(n+1) for x in range(n+1)]
    mesh["triangles"] = []
    for y in range(n):
        for x in range(n):
            a, b = y*(n+1)+x, y*(n+1)+x+1
            d, c = (y+1)*(n+1)+x, (y+1)*(n+1)+x+1
            mesh["triangles"].extend([[a, b, d], [b, c, d]])
    mesh["provenance"] = {"source": "synthetic unit square, uniform anti-diagonal grid",
                          "preprocessing": [f"generated {n} by {n} cells; no measured data"]}
    mesh["mesh_digest"] = mesh_digest(mesh)
    request["source_vertex"], request["target_vertex"] = 0, (n+1)**2-1
    return request


def study():
    uniform = [run(grid_request(n)) for n in (1, 2, 4, 8)]
    coarse = json.loads((Path(__file__).parent / "request.json").read_bytes())
    aligned = deepcopy(coarse)
    mesh = aligned["mesh"]
    mesh["vertices"].append([.5, .5, 0.0])
    mesh["triangles"] = [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    mesh["provenance"]["preprocessing"] = ["split shared diagonal at its midpoint and subdivide both faces"]
    mesh["mesh_digest"] = mesh_digest(mesh)
    result = {"schema": "isgt.planar-refinement-study.v1", "uniform_anti_diagonal": uniform,
              "aligned_midpoint_refinement": [run(coarse), run(aligned)],
              "reference": "continuous unit-square corner distance sqrt(2)",
              "conclusion": "Uniform anti-diagonal subdivision preserves the edge-direction bias in these four grids; the midpoint refinement supplies a straight edge path. No universal convergence claim."}
    result["artifact_digest"] = digest(result)
    return result


if __name__ == "__main__":
    print(json.dumps(study(), sort_keys=True, indent=2, allow_nan=False))
