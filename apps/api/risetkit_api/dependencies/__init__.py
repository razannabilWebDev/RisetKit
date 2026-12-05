"""FastAPI dependency providers."""

from risetkit_core.config import Settings, get_settings

from risetkit_api.dependencies.services import (
    get_paper_service,
    get_project_service,
)
from risetkit_api.dependencies.sources import get_sources

__all__ = [
    "Settings",
    "get_paper_service",
    "get_project_service",
    "get_settings",
    "get_sources",
]
