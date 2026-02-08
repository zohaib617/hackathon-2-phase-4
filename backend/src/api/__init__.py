"""
API routes package for TodoApp Backend API.

This package contains all API route handlers organized by resource.
"""

from src.api.auth import router as auth_router
from src.api.tasks import router as tasks_router
from src.api.v1.chat import router as chat_router

__all__ = ["auth_router", "tasks_router", "chat_router"]
