"""Health check contract.

This schema is part of the public API versioned under ``/api/v1``. The Web
shell and the future CLI both consume this exact shape, so there is only one
source of truth for reachability and readiness state.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class ServiceStatus(StrEnum):
    OK = "ok"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class HealthResponse(BaseModel):
    """Response for ``GET /api/v1/health``."""

    status: ServiceStatus = ServiceStatus.OK
    service: str = "risetkit-api"
    version: str
    environment: str
    database: ServiceStatus = Field(
        default=ServiceStatus.UNAVAILABLE,
        description="Reachability of the configured PostgreSQL database.",
    )
    request_id: str | None = Field(
        default=None,
        description="Echo of the X-Request-ID header for structured tracing.",
    )
