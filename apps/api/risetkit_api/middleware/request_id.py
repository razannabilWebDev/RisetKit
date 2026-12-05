"""Attach a request ID to every request for structured logging / tracing.

NFR-OBS-01: structured logs include request/job IDs but exclude secrets and
full document text. This middleware only handles the correlation ID; it never
logs request bodies.
"""

from __future__ import annotations

import logging
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("risetkit.api")

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Ensure every response carries a request ID and log one structured line."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex
        request.state.request_id = request_id
        try:
            response = await call_next(request)
        except Exception:
            # Never log exception bodies: they may contain secrets or document text.
            logger.exception(
                "request_failed",
                extra={"request_id": request_id, "path": request.url.path},
            )
            raise
        response.headers[REQUEST_ID_HEADER] = request_id
        logger.info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
            },
        )
        return response
