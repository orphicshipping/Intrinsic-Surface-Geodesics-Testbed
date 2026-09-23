# Intrinsic Surface Geodesics Testbed in the instrumentation stack

Notation Systems develops computational instrumentation and evidence infrastructure.
This component supplies an experimental **mesh-edge shortest-path baseline** for
investigating declared piecewise-flat surfaces. The
[stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md)
tracks workbench deployment separately from provider implementation.

| Property | Delivered scope |
| --- | --- |
| Implementation | Dijkstra edge paths; continuous surface solver unimplemented |
| Public API | `intrinsic_surface_geodesics.run` and `validate_request` |
| CLI | Bounded JSON stdin to `python -m intrinsic_surface_geodesics` |
| Input | Provenanced triangle mesh, vertex endpoints, settings and tolerance declarations |
| Output | Retained request, quality report, distances, path, bounds and content digest |
| Workbench seam | Explicit adapter can pin this executable package; this repository does not deploy CIW |

The [contract](CONTRACT.md) separates a mesh declaration from numerical output.
Source and coordinate declarations remain explicit. Edge-graph discretization
error is distinct from scan noise and calibration uncertainty; no measured
covariance is manufactured. A numerical path is not a robot command, a physical
measurement, a state estimate or an acceptance decision.

Content digests identify the mesh, exact request and result. Execution occurrence,
provider revision and independent verification identities belong to an explicit
integration envelope; repeated identical computations deliberately retain the
same standalone artifact digest. The module does not claim invocation freshness.

CIW integrations must use exact provider revisions. Display names and repository
locations do not rename packages, schemas or historical pins. Private customer
state and calibration knowledge remain outside this public component. MIT
licensing here does not grant rights to supplied mesh data.
