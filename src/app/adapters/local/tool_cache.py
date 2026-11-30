"""TTL cache for read-only tool results (local MCP tooling optimisation).

Read-only tools (SIEM lookups: host status, IP history) are idempotent within a short
window, so repeated calls with the same arguments are served from cache instead of
re-running the tool. Mutating/destructive tools are never cached. ``ttl <= 0`` disables.
The clock is injectable so expiry is testable.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from typing import Any

from triage_copilot.investigation.tools import Tool


class ToolResultCache:
    def __init__(self, ttl: float = 60.0, now: Callable[[], float] = time.monotonic) -> None:
        self._ttl = ttl
        self._now = now
        self._store: dict[str, tuple[float, dict[str, Any]]] = {}
        self.hits = 0
        self.misses = 0

    def _key(self, name: str, args: dict[str, Any]) -> str:
        return f"{name}:{json.dumps(args, sort_keys=True, default=str)}"

    def run(self, tool: Tool, args: dict[str, Any]) -> dict[str, Any]:
        if self._ttl <= 0 or not tool.read_only:
            return tool.run(args)
        key = self._key(tool.name, args)
        entry = self._store.get(key)
        if entry is not None and (self._now() - entry[0]) < self._ttl:
            self.hits += 1
            return entry[1]
        result = tool.run(args)
        self._store[key] = (self._now(), result)
        self.misses += 1
        return result
