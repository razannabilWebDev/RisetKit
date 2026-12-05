"""Health routes.

All routes are mounted under ``/api/v1``. A router stays thin: it calls the
infrastructure probe and returns a typed schema.
"""

from __future__ import annotations

from fastapi import APIRouter, Request

from risetkit_api import __version__
from risetkit_api.db import check_database
from risetkit_api.schemas.health import HealthResponse, ServiceStatus

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    """Report API liveness and database readiness.

    Liveness is implicit: if this response arrives, the process is alive.
    ``database`` is reported separately so orchestrators can distinguish a
    degraded backend from a crashed one.
    """
    from risetkit_core.config import get_settings

    settings = get_settings()
    database = ServiceStatus.OK if check_database() else ServiceStatus.UNAVAILABLE
    status = (
        ServiceStatus.OK if database == ServiceStatus.OK else ServiceStatus.DEGRADED
    )
    return HealthResponse(
        status=status,
        version=__version__,
        environment=settings.environment,
        database=database,
        request_id=getattr(request.state, "request_id", None),
    )
