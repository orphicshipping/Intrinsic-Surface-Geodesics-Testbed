# First-release acceptance gate

The first release must demonstrate:

- explicit length units and coordinate-frame metadata;
- stable mesh hashing after canonical serialization;
- detection of degenerate faces, boundary edges, non-manifold edges, and components;
- zero self-distance, path endpoint agreement, and non-negative distance;
- convergence toward analytic plane, cylinder, and sphere references under refinement;
- reported discretization error versus edge length and mesh anisotropy;
- controlled vertex-noise experiments with fixed seeds and recorded amplitudes;
- separation of solver tolerance from geometric and measurement perturbation;
- deterministic JSON containing input digest, method version, checks, and limitations.

A visually plausible path is not evidence of convergence or physical accuracy.
