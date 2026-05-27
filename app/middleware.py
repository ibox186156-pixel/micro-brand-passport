import logging
import time
import uuid
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

logger = logging.getLogger("micro_brand_passport")


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach request IDs and emit compact access logs."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        start_time = time.perf_counter()

        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["x-request-id"] = request_id

        logger.info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        if hasattr(request.app.state, "metrics"):
            request.app.state.metrics.record_request(response.status_code)
        return response


class InMemoryRateLimitMiddleware(BaseHTTPMiddleware):
    """Simple local rate limiter suitable for personal development and demos."""

    def __init__(self, app: ASGIApp, max_requests: int, window_seconds: int) -> None:
        super().__init__(app)
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._requests: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path == "/health":
            return await call_next(request)

        client_key = request.client.host if request.client else "unknown"
        now = time.monotonic()
        request_times = self._requests[client_key]

        while request_times and now - request_times[0] > self._window_seconds:
            request_times.popleft()

        if len(request_times) >= self._max_requests:
            return Response(
                content='{"detail":"Rate limit exceeded."}',
                media_type="application/json",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        request_times.append(now)
        return await call_next(request)
