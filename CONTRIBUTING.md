# Contributing

Keep the project status `planned` until executable reference cases and their
validation exist. Document only delivered capabilities and retain explicit
limits on every claim.

- Every mesh must declare units, coordinate frame, source, preprocessing and digest.
- Separate geometric discretization error from scan noise and calibration uncertainty.
- Reject or explicitly flag topology and quality defects; never silently repair evidence.
- Smooth Jacobi propagation, scanner calibration and robot motion control are outside this project.
- Physical-data claims require repeated measurements and an independent reference.

Run `python -m unittest discover -s tests -v` after changing the scaffold.
Preserve concurrent work and do not force-push shared history.
