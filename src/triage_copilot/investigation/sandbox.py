"""Bounded execution for remediation tools.

Response actions have external effect, so each tool call runs under a wall-clock limit
with its errors captured: a tool that hangs or raises returns a controlled ``aborted``
result instead of propagating an exception or blocking the run. This is the in-process
guardrail; a production adapter would run the action in an ephemeral container with
CPU/memory/IO quotas and a controlled egress (see docs/REMEDIATION_PORTS.md).
"""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from typing import Any

from triage_copilot.investigation.tools import Tool

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_S = 10.0


def run_tool_sandboxed(
    tool: Tool, args: dict[str, Any] | None = None, timeout_s: float = DEFAULT_TIMEOUT_S
) -> dict[str, Any]:
    """Run ``tool`` under a time limit, returning a controlled result on timeout/error."""
    args = args or {}
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(tool.run, args)
        try:
            return future.result(timeout=timeout_s)
        except FutureTimeout:
            logger.warning("tool %s aborted: exceeded %.1fs limit", tool.name, timeout_s)
            return {"status": "aborted", "reason": f"timeout after {timeout_s:.1f}s"}
        except Exception as exc:  # noqa: BLE001 - any tool failure is contained, not propagated
            logger.warning("tool %s aborted: %s", tool.name, exc)
            return {"status": "aborted", "reason": str(exc)}
