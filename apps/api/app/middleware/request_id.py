import uuid
from typing import Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to generate and propagate X-Request-ID header."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and add X-Request-ID."""
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

        # Store request_id in state for later use
        request.state.request_id = request_id

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        return response
