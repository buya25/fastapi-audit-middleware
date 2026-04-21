from __future__ import annotations

import time
import uuid
from typing import Callable, Optional, Sequence

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from .models import AuditEvent, AuditSink


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Starlette / FastAPI middleware that emits an AuditEvent after every response.

    Parameters
    ----------
    app:
        The ASGI application.
    sink:
        Async callable that receives each AuditEvent.
    exclude_paths:
        Paths that should not be audited (e.g. ``["/health", "/metrics"]``).
    user_id_extractor:
        Async callable ``(request) -> Optional[str]``. Extracts the current user ID
        from the request after auth guards have run.
    add_request_id:
        When True, a ``X-Request-ID`` header is injected into both request and response.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        sink: AuditSink,
        exclude_paths: Sequence[str] = (),
        user_id_extractor: Optional[Callable[[Request], object]] = None,
        add_request_id: bool = True,
    ) -> None:
        super().__init__(app)
        self._sink = sink
        self._exclude = set(exclude_paths)
        self._user_id_extractor = user_id_extractor
        self._add_request_id = add_request_id

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.url.path in self._exclude:
            return await call_next(request)

        request_id: Optional[str] = None
        if self._add_request_id:
            request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
            request.state.request_id = request_id

        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        if self._add_request_id and request_id:
            response.headers["X-Request-ID"] = request_id

        user_id: Optional[str] = None
        if self._user_id_extractor:
            try:
                result = self._user_id_extractor(request)
                if hasattr(result, "__await__"):
                    user_id = await result  # type: ignore[misc]
                else:
                    user_id = result  # type: ignore[assignment]
            except Exception:
                pass

        event = AuditEvent(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
            client_ip=request.client.host if request.client else "unknown",
            user_id=user_id,
            request_id=request_id,
        )

        await self._sink(event)

        return response
