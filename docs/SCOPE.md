# Scope

**Status: experimental executable baseline.** The delivered algorithm is
Dijkstra on the undirected mesh-edge graph, with lengths derived from supplied
3D coordinates. Endpoints must be existing vertices. The mesh is a declared
piecewise-flat surface; its source, preprocessing, frame, units and digest are
retained. The numerical bounds do not validate its relation to a physical object.

The baseline supports up to 256 vertices and 512 nondegenerate triangles with
manifold vertex links, including boundary and disconnected components. It rejects
coincident vertices, duplicate faces, isolated vertices and nonmanifold topology.
Inconsistent orientation is flagged because edge length does not depend on it.
Self-intersection, global embedding validity and geometric fidelity are unchecked.

The edge path is admissible on the declared mesh and supplies a numerical upper
bound on its continuous surface distance. The Euclidean chord supplies a lower
bound. The reported gap is an interval width, not the measured algorithm error
unless an independent reference establishes the lower bound as exact. Floating
point bounds are not outward-rounded interval certificates.

## Unimplemented and excluded

- continuous surface paths crossing face interiors or barycentric endpoints;
- heat-method, fast-marching or exact continuous geodesic solvers;
- a universal mesh-refinement convergence guarantee;
- scanner calibration, registration or uncertainty estimation;
- smooth Jacobi fields and local curvature sensitivity;
- robot dynamics, collision avoidance or production control;
- deciding whether a component passes inspection;
- physical accuracy from synthetic geometry alone.

Discretization, scan noise and calibration remain separate unestimated quantities.
The finite planar study is analytical software evidence only.
