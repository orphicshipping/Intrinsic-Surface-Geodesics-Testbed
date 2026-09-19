# Development workflow

- Work on `main`; fetch before publishing and never force-push.
- Keep status `planned` until analytic references and refinement tests are executable.
- Every mesh must declare units, coordinate frame, source, preprocessing, and digest.
- Separate geometric discretization error from scan noise and calibration uncertainty.
- Reject or explicitly flag topology and quality defects; never silently repair evidence.
- Do not duplicate smooth-manifold Jacobi propagation or robot motion planning here.
- Physical-data claims require repeated measurements and an independent reference.
