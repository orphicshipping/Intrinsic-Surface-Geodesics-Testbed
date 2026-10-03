# Mesh Path

**Find paths along mesh edges and inspect distance bounds, geometry quality and numerical limits.**

| NET micro-tool | Identity and scope |
| --- | --- |
| User-facing name | **Mesh Path** |
| Proposed NET operation | `geometry.mesh_path` |
| Implementation repository | `Intrinsic-Surface-Geodesics-Testbed` |
| Existing import and CLI module | `intrinsic_surface_geodesics` |
| Current boundary | Dijkstra shortest paths along the edges of a declared triangle mesh; not continuous surface geodesics |

`geometry.mesh_path` is the agreed NET-facing target, **not a newly registered
command or an implemented Blender/Godot/Bevy plugin**. Use the existing JSON and
Python interfaces below. The current answer is edge-constrained: the friendly
name must not be advertised as an exact shortest path through triangle interiors.
**Surface Path** is the separate tool for supported analytic curved-surface models.

NET owns session composition, revision binding and dispatch; this provider owns
mesh checks and path computation. Evidence, operation specifications, execution
attempts and verification records remain distinct. Repository URLs, package
imports, schemas, digests and licence terms are unchanged.

## Organization

**Notation Systems Inc** is a scientific computing and systems engineering company developing computational instruments, software, and interactive environments for understanding and building physical and virtual systems.

Its development direction connects measurement, state estimation and sensor fusion, scientific modelling, simulation, and execution, from materials and machines to interactive worlds.

As the parent organization, it operates through three divisions:

| Division | Focus |
| --- | --- |
| **Notations Gaming** | Games, graphics, world building, interactive environments, and gameplay simulation |
| **Notations Manufacturing** | Design, machinery integration, process development, fabrication, and production systems |
| **Notations Laboratories** | Research and experimental validation in scientific computing, measurement, physics and chemistry modelling, materials, and simulation |

**Repository role:** **Notations Laboratories**. Mesh Path computes Dijkstra paths along edges of a declared triangle mesh and reports geometry quality and numerical limits. It supplies a bounded path primitive for investigation of physical and virtual geometry; the current path is an edge-constrained upper bound on continuous surface distance. Continuous surface geodesics and application validation remain separate work.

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
