# backend/app/api/v1/__init__.py
from .incidents import router as incidents_router
from .health import router as health_router