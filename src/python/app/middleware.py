from __future__ import annotations

import contextvars
import uuid
from typing import Optional

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response


correlation_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)


def get_correlation_id() -> Optional[str]:
    return correlation_id_var.get()


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, header_name: str = "x-correlation-id") -> None:
        super().__init__(app)
        self._header_name = header_name.lower()

    async def dispatch(self, request: Request, call_next) -> Response:
        incoming = request.headers.get(self._header_name)
        cid = incoming.strip() if incoming else str(uuid.uuid4())
        token = correlation_id_var.set(cid)
        try:
            response: Response = await call_next(request)
            response.headers[self._header_name] = cid
            return response
        finally:
            correlation_id_var.reset(token)
