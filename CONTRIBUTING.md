# Contributing

The current `experimental` status covers the executable edge-path baseline and
its analytical tests. Keep continuous surface geodesics explicitly unimplemented
until their solver and independent references exist. Document only delivered
capabilities and retain explicit limits on every claim.

- Every mesh must declare units, coordinate frame, source, preprocessing and digest.
- Separate geometric discretization error from scan noise and calibration uncertainty.
- Reject or explicitly flag topology and quality defects; never silently repair evidence.
- Smooth Jacobi propagation, scanner calibration and robot motion control are outside this project.
- Physical-data claims require repeated measurements and an independent reference.

After installing with `python -m pip install -e .`, run
`python -m unittest discover -s tests -v` and `python scripts/check_installed.py`.
Preserve concurrent work and do not force-push shared history.
