from .auth import router as auth_router
from .core import router as core_router

__all__ = ["core_router", "auth_router"]
