# A finite planar refinement study

Run `python examples/refinement_study.py > refinement-study.json`. Every row
contains the complete request, declared generated mesh, quality report, result
and artifact digest. CI retains this report as an artifact on Linux and Windows.

The reference is the unit square in the xy plane, from (0,0) to (1,1). Its
continuous surface distance is analytically sqrt(2), approximately 1.414214.
The initial two faces share the other diagonal, between (1,0) and (0,1).

| Subdivisions per side | Vertices | Triangles | Edge distance | Gap to exact planar reference |
| --- | --- | --- | --- | --- |
| 1 | 4 | 2 | 2 | 0.585786 |
| 2 | 9 | 8 | 2 | 0.585786 |
| 4 | 25 | 32 | 2 | 0.585786 |
| 8 | 81 | 128 | 2 | 0.585786 |

Every cell uses the same anti-diagonal. Horizontal and vertical edges still give
distance 2, and the available diagonal direction cannot shorten the required
positive-x, positive-y displacement. Finer triangles alone have not removed the
edge-direction bias in these four meshes. This is a counterexample to claiming
that this refinement strategy necessarily approaches continuous distance.

A second refinement splits the initial shared diagonal at its midpoint and
subdivides both original faces into two. Its five vertices and four triangles
include the path (0,0) -> (.5,.5) -> (1,1). The computed edge distance becomes
sqrt(2), closing the planar reference gap. This improvement depends on adding
the needed path directions; it is not a general convergence guarantee.

Both studies concern generated, noise-free mesh declarations. They do not
estimate scan error, calibration uncertainty or error between a mesh and an
unknown smooth or physical surface.
