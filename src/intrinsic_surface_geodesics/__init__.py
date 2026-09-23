"""Edge-constrained distances on declared piecewise-flat triangle meshes."""
from .solver import canonical, digest, mesh_digest, run, validate_request

__all__ = ["canonical", "digest", "mesh_digest", "run", "validate_request"]
__version__ = "0.1.0"
