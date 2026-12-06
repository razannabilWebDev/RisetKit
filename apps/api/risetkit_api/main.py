"""FastAPI application entry point.

Single backend for Web and CLI. All public endpoints live under ``/api/v1``.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI

from risetkit_api import __version__
from risetkit_api.middleware import RequestIDMiddleware
from risetkit_api.routers import documents as documents_router
from risetkit_api.routers import health as health_router
from risetkit_api.routers import literature as literature_router
from risetkit_api.routers import matrices as matrices_router
from risetkit_api.routers import papers as papers_router
from risetkit_api.routers import projects as projects_router
from risetkit_api.routers import questions as questions_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(
    title="RisetKit API",
    description="Evidence-first research workspace API.",
    version=__version__,
)

app.add_middleware(RequestIDMiddleware)
app.include_router(health_router.router, prefix="/api/v1")
app.include_router(projects_router.router, prefix="/api/v1")
app.include_router(literature_router.router, prefix="/api/v1")
app.include_router(papers_router.router, prefix="/api/v1")
app.include_router(documents_router.router, prefix="/api/v1")
app.include_router(questions_router.router, prefix="/api/v1")
app.include_router(matrices_router.router, prefix="/api/v1")


@app.get("/health", include_in_schema=False)
def root_health() -> dict[str, str]:
    """Lightweight liveness probe for Docker/load balancers (no DB hit)."""
    return {"status": "ok", "service": "risetkit-api", "version": __version__}
