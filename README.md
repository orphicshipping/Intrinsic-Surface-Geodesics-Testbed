# Intrinsic Surface Geodesics Testbed

Research scaffold for reproducible geodesic-distance and path experiments on
triangle meshes derived from known surfaces and measured physical geometry.

**Status: planned.** This repository specifies the validation ladder and evidence
contract; it does not yet claim a mesh-geodesic implementation.

## Research question

When a physical surface is observed as an imperfect mesh, which path and distance
conclusions remain stable under discretization, scan noise, and calibration error?

## First release

The first implementation milestone will:

1. ingest a triangle mesh with explicit units, frame, topology, and provenance;
2. reject or report degenerate faces, non-manifold edges, and disconnected regions;
3. compute intrinsic distance and recover a path using one declared method;
4. compare plane, cylinder, and sphere meshes with analytic reference distances;
5. run mesh-refinement and controlled-perturbation studies;
6. emit a deterministic JSON record with mesh digest, method, tolerances, errors,
   warnings, and artifact digest.

The exact gate is in [docs/FIRST-RELEASE.md](docs/FIRST-RELEASE.md).

## Portfolio and physical-data role

This project owns discrete intrinsic paths on measured or generated surface meshes.
It consumes geometry; it does not own scanner calibration, Jacobi propagation, or
robot control. Its natural bridge to the Curved-Surface Geodesic Sensitivity project
is a later comparison between finite path perturbations on scanned coupons and local
Jacobi predictions on a declared smooth model.

The exact bridge is the [Curved-Surface Geodesic Sensitivity](https://github.com/giasonpooni/Curved-Surface-Geodesic-Sensitivity-Runtime)
evidence contract; [Flat-Torus Geodesic Reference](https://github.com/giasonpooni/Flat-Torus-Geodesic-Reference)
remains an analytic regression source, not a mesh implementation dependency.

An industrial pilot should use a manufactured coupon with fiducials, repeated scans,
and independent path-length measurements. Until then, any inspection or tool-path
benefit remains a proposed use case.

## Scaffold validation

```bash
python -m unittest discover -s tests -v
```

See [docs/SCOPE.md](docs/SCOPE.md) for exclusions and the implementation sequence.

## License

MIT.
