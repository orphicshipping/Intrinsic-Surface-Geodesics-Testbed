# Intrinsic Surface Geodesics Testbed

Part of **Notation Systems' computational instrumentation and evidence infrastructure**.

**Status: experimental.** This repository implements a bounded Dijkstra baseline
on the Euclidean edge lengths of a declared triangle mesh. Its answer is an
**edge-constrained upper bound** on continuous distance on that piecewise-flat
mesh. A continuous surface geodesic solver is not implemented.

For example, the supplied unit-square mesh gives corner-to-corner edge distance
`2`, while a path through triangle interiors has length `sqrt(2)`. Refining the
mesh need not eliminate that edge-direction bias.

## Run

Python 3.11 or newer; the runtime uses only the standard library.

```sh
python -m pip install .
python -m intrinsic_surface_geodesics < examples/request.json
python -m unittest discover -s tests -v
python -m pip install "setuptools>=77" wheel
python scripts/check_installed.py
python examples/refinement_study.py > refinement-study.json
```

The first command-line example uses shell input redirection. On PowerShell:

```powershell
Get-Content -Raw examples/request.json | python -m intrinsic_surface_geodesics
```

The public API is `run(request: dict) -> dict` and
`validate_request(request: dict) -> dict`. Validation returns a detached copy
without rewriting numeric types or provenance. See [the JSON contract](docs/CONTRACT.md).

```python
import json
from pathlib import Path
from intrinsic_surface_geodesics import run

result = run(json.loads(Path("examples/request.json").read_bytes()))
print(result["solution"]["target_path"])
print(result["bounds"])
```

## Delivered boundary

The result retains the exact request, mesh provenance, settings, a quality report,
all source-to-vertex edge distances, one deterministic target path, Euclidean
lower bounds, a target gap, an explicit tolerance budget and content digests.
Disconnected targets return `null` distance and an empty path. Degenerate,
duplicate, coincident, isolated and nonmanifold geometry is refused. Boundaries,
disconnection and inconsistent face orientation are reported; self-intersections
are not checked. No geometry is silently repaired.

```mermaid
flowchart LR
  M["Declared mesh and provenance"] --> Q["Quality and contract checks"]
  Q --> D["Dijkstra on mesh edges"]
  D --> R["Path, distances, numerical bounds and digest"]
  R --> W["Explicit source-pinned workbench adapter"]
```

The tests exercise analytical planar and folded meshes, rotation and scaling,
disconnection, topology defects, JSON refusals and refinement. CI runs them from
an isolated installed wheel on Linux and Windows. The [finite refinement study](docs/REFINEMENT.md)
shows both persistent bias under one subdivision family and improvement when a
refinement introduces an aligned edge path. It does not establish convergence
for arbitrary meshes.

[CGAL's surface shortest-path package](https://doc.cgal.org/latest/Surface_mesh_shortest_path/index.html)
supports paths through face interiors and face locations. That is a different,
unimplemented capability here. The present distance bounds concern the declared
mesh, not an unknown scanned object: scan noise, calibration uncertainty and
physical accuracy are not established.

[Notations Engineering Terminal (CIW)](https://github.com/giasonpooni/Notations-Engineering-Terminal)
· [Stack map](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/main/docs/STACK.md)
· [Component boundary](docs/STACK_ROLE.md) · [Scope](docs/SCOPE.md)
· [Contributor invariants](CONTRIBUTING.md)

MIT. See [LICENSE](LICENSE).
