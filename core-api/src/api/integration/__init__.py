"""
F13-OS API Endpoints Package
"""

try:
    from .f13_endpoints import router as f13_router
except ImportError:
    f13_router = None

__all__ = ['f13_router']

