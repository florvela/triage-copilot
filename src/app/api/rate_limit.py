"""Request rate limiting for the API (LLM06 Unbounded Consumption).

A multiagent investigation fans out into many LLM and retrieval calls, so an unthrottled HTTP
entry point lets a single client drive unbounded compute. This middleware caps requests per
client over a sliding window and answers ``429`` once the window is full. The per-investigation
call/token quota is enforced separately in the orchestrator via
:class:`triage_copilot.investigation.budget.Budget`.

Defaults are permissive so the CLI and local use are never throttled; tighten them with
``API_RATE_LIMIT`` / ``API_RATE_WINDOW`` (``0`` disables the limiter entirely).
"""

from __future__ import annotations

import os
import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse


class SlidingWindowLimiter:
    """Per-key sliding-window counter. ``limit <= 0`` disables limiting."""

    def __init__(self, limit: int, window_s: float, now=time.monotonic) -> None:
        self.limit = limit
        self.window = window_s
        self._now = now
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        if self.limit <= 0:
            return True
        now = self._now()
        hits = self._hits[key]
        while hits and (now - hits[0]) >= self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            return False
        hits.append(now)
        return True


def install_rate_limit(app) -> None:
    """Attach the rate-limit middleware to a FastAPI app, configured from the environment."""
    limiter = SlidingWindowLimiter(
        limit=int(os.getenv("API_RATE_LIMIT", "120")),
        window_s=float(os.getenv("API_RATE_WINDOW", "60")),
    )

    @app.middleware("http")
    async def _rate_limit(request: Request, call_next):
        client = request.client.host if request.client else "anonymous"
        if not limiter.allow(client):
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "rate limit exceeded",
                    "limit": limiter.limit,
                    "window_s": limiter.window,
                },
                headers={"Retry-After": str(int(limiter.window))},
            )
        return await call_next(request)
