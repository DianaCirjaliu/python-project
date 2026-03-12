from .auth import router as auth_router
from .core import router as core_router
from .files import router as file_router

__all__ = ["core_router", "auth_router", "file_router"]
