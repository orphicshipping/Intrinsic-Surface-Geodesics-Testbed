# Intrinsic Surface Geodesics Testbed in the instrumentation stack

Notation Systems develops computational instrumentation and evidence infrastructure for industrial and cyber-physical systems.
This component owns **intrinsic paths on triangle meshes**. The [stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md) locates all public components and distinguishes implemented paths from specifications and scaffolds.

## Current boundary

| Property | Scope |
| --- | --- |
| Implementation | Planned scaffold; metadata checks only |
| Workbench connection | No numerical implementation or adapter |
| Inputs | Proposed subject: triangle meshes with declared intrinsic geometry. |
| Outputs | Current deliverable: project declaration, scope and scaffold checks. |

It does not yet provide mesh geodesics, scanner registration or robot path planning. Smooth-surface sensitivity remains a separate component.

## Declared evidence boundary

```mermaid
flowchart TD
I["Proposed mesh, units and frame"] -. "required declaration" .-> E["Declared evidence boundary"]
  P["Source, preprocessing and digest"] -. "required provenance" .-> E
  Q["Mesh-quality report"] -. "required diagnostic" .-> E
  R["Reference error and refinement study"] -. "required validation" .-> E
  B["Tolerance budget and artifact digest"] -. "required evidence" .-> E
  E -. "not implemented" .-> N["No numerical admission or path result"]
```

Dotted arrows show existing declared evidence requirements, not executable mesh checks or a solver. Source and coordinate declarations must remain explicit. Geometric discretization error is distinct from scan noise and calibration uncertainty; no measured covariance is manufactured by a metadata check. The scaffold supplies no mesh path, smooth Jacobi propagation, scanner registration or robot command.

[Instrumentation diagram atlas](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/DIAGRAMS.md).

## Interoperability

Integrations use the component's documented contract and an explicit adapter. They preserve source observations, ordered quantities, units, coordinate/frame meaning, time semantics, missingness and declared uncertainty where applicable. An unimplemented field or conversion must be reported as unsupported rather than silently inferred.

Evidence identity names the source record; operation identity names the versioned computation; execution identity names an invocation; result identity names its output; verification identity names a scoped check. These are integration requirements, not a claim that every standalone repository already implements all five record types.

Display names and repository locations do not rename packages, schemas, operation IDs, retained corpus keys or historical runtime pins. CIW integrations use the exact source revisions named in its runtime manifests and operating guides; a provider's current default branch is not a substitute for that binding. Published numerical records retain their original run scope.

## Technical references

- [Overview and runnable instructions](../README.md)
- [docs/SCOPE.md](SCOPE.md)
- [CONTRIBUTING.md](../CONTRIBUTING.md)

Private customer state, deployment configuration and calibration knowledge are outside this public component description. Applicable repository licenses and source-data rights remain controlling; a shared stack identity is not a license grant or a change of repository visibility.
