# Mesh-edge request and result

`run(request)` returns `isgt.edge-geodesic-result.v1`. `validate_request(request)`
validates both structure and mesh quality, returning a detached, unnormalized
copy. Neither API modifies the input. [The example](../examples/request.json)
is the complete versioned request shape; unknown fields are refused.

`schema` is `isgt.edge-geodesic-request.v1`. `mesh` contains:

- `vertices`: 3..256 triples of finite real coordinates, magnitude at most 1e6;
- `triangles`: 1..512 triples of distinct integer vertex indices;
- `units`: `m`, `mm` or `normalized_length`; no automatic conversion;
- `coordinate_frame`: a nonempty declared frame;
- `provenance`: nonempty `source` and explicit `preprocessing` string list;
- `mesh_digest`: digest of every other mesh field, including provenance.

`source_vertex` and `target_vertex` are integer vertex indices. Booleans are not
numbers or indices. Descriptions are at most 512 characters and preprocessing
has at most 32 entries. The request's canonical encoding is at most 128 KiB.

`settings.algorithm` must be `edge_dijkstra`. The dimensionless
`minimum_triangle_quality` lies in [0,.01]. Quality is twice triangle area divided
by the square of its longest edge; triangles at or below the threshold are
refused. `distance_absolute_tolerance`, in the declared length unit, lies in
[0,.001]. It permits only floating-point residual in the chord-versus-path
inequality. It is not a stopping threshold, a geometric accuracy assertion or a
tie-breaking tolerance. Dijkstra uses strict floating-point improvement, sorted
neighbors and vertex-index heap ordering to select ties deterministically.

The `tolerance_budget` is exactly `discretization: not_estimated`,
`scan_noise: not_established`, `calibration: not_established`. No covariance or
claimed measurement uncertainty is inferred. Binary64 calculations can lose
information in ill-conditioned geometry; a violated numerical residual tolerance
causes refusal. There is no interval-arithmetic guarantee.

The result retains `request`, `request_digest`, `mesh_digest`, `mesh_quality`,
`solution`, `bounds`, `tolerance_budget`, `authority`, and `artifact_digest`.
`claim_scope` is `edge_constrained_upper_bound_on_declared_piecewise_flat_mesh`.
`algorithm` is `edge_dijkstra.v1`.

`solution.vertex_distances` follows original vertex order; unreachable vertices
use JSON `null`. `target_path` is a list of original indices, empty if unreachable.
`target_distance` is null in that case, and `reachable` is false. Source equals
target yields a one-vertex path and zero distance. Boundaries and component labels
are retained in the quality report. Quality defects are refused; orientation
conflicts are reported without changing the metric, and self-intersections are
explicitly `not_checked`.

`bounds` retains all Euclidean chord lower bounds plus `target_lower_bound`,
`target_upper_bound`, `target_gap`, `triangle_inequality_residual_max`, and
`roundoff_certification: not_established`. Upper bound and gap are null for an
unreachable target. A finite gap is max(0, edge distance minus chord), clipping
only a possible negative floating residual already constrained by the declared
tolerance. On a folded mesh the chord need not lie on the surface, so the gap
must not be relabelled as actual error against the continuous geodesic.

Digests use `sha256:` plus the hexadecimal SHA-256 of UTF-8 JSON with sorted keys,
separators `(',', ':')`, `ensure_ascii=False`, and `allow_nan=False`.
`artifact_digest` excludes only itself. Integer and float spellings remain
distinct in the retained request (`1` versus `1.0`). JSON whitespace is not retained;
a surrounding evidence system should identify original transport bytes separately.
Digests are content identities, not signatures or attestations of mesh provenance.

The CLI reads at most 128 KiB plus one byte, rejects duplicate fields, nonfinite
numbers and malformed UTF-8, and writes one result to stdout. Refusal produces
`isgt.refusal.v1` JSON on stderr, no stdout result, and exit status 2. It accepts
no artifact-supplied filesystem paths or executable bindings.
