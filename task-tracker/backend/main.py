"""ASGI entry point for the Task Tracker backend.

The FastAPI application is defined in ``app.main``; this module re-exports it
so the server can be started as ``uvicorn backend.main:app``.
"""

from app.main import app

__all__ = ["app"]
