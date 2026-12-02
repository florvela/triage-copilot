"""Bounded execution for remediation tools and for agent-generated calculations.

Two layers, both guardrails against "excessive agency":

* :func:`run_tool_sandboxed` — response actions have external effect, so each tool call runs
  under a wall-clock limit with its errors captured: a tool that hangs or raises returns a
  controlled ``aborted`` result instead of propagating or blocking the run.
* :func:`run_python_sandboxed` / :class:`ProcessSandbox` — the agent may need a deterministic
  calculation over *already-retrieved* evidence (count events, correlate extracts, compare
  lists) that is wrong to hand to the LLM and not worth a rigid tool. That code runs in a
  separate, isolated process (``python -I -B -S``) with a restricted builtins set (no imports,
  no file/network access) and POSIX resource limits (CPU time, address space, no file writes),
  plus a wall-clock timeout as the backstop. It receives only the context passed in and never
  touches the data source. See the security notes in ``docs/REMEDIATION_PORTS.md``.

A production adapter would additionally run the action in an ephemeral container with
CPU/memory/IO quotas and a controlled egress.
"""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from triage_copilot.investigation.tools import Tool

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_S = 10.0

# Defaults for the code sandbox: short CPU budget, bounded memory, hard wall-clock cut.
DEFAULT_CODE_TIMEOUT_S = 5.0
DEFAULT_CPU_S = 2
DEFAULT_MEM_MB = 512

_CHILD = Path(__file__).with_name("_sandbox_child.py")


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


@dataclass
class SandboxResult:
    status: str  # ok | error | aborted
    value: Any = None
    reason: str = ""


def run_python_sandboxed(
    code: str,
    context: dict[str, Any] | None = None,
    *,
    timeout_s: float = DEFAULT_CODE_TIMEOUT_S,
    cpu_s: int = DEFAULT_CPU_S,
    mem_mb: int = DEFAULT_MEM_MB,
) -> SandboxResult:
    """Run ``code`` in an isolated subprocess over ``context`` only; return its ``result``.

    The code runs with a restricted builtins set (no imports, no file/network access) under
    POSIX resource limits and a wall-clock timeout. It must assign the output to a ``result``
    variable, which has to be JSON-serialisable. Any failure (error, timeout, or a limit the
    kernel enforces by killing the child) comes back as a controlled ``SandboxResult``.
    """
    payload = json.dumps(
        {"code": code or "", "context": context or {}, "limits": {"cpu_s": cpu_s, "mem_mb": mem_mb}}
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "-S", str(_CHILD)],
            input=payload,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        logger.warning("sandbox aborted: exceeded %.1fs wall-clock limit", timeout_s)
        return SandboxResult(status="aborted", reason=f"timeout after {timeout_s:.1f}s")

    if proc.returncode != 0:
        # Killed by a resource limit (e.g. SIGXCPU on CPU time) or crashed before writing output.
        detail = (proc.stderr.strip().splitlines() or [f"exit {proc.returncode}"])[-1]
        logger.warning("sandbox aborted: %s", detail)
        return SandboxResult(status="aborted", reason=detail)

    try:
        out = json.loads((proc.stdout.strip().splitlines() or [""])[-1])
    except (ValueError, IndexError):
        return SandboxResult(status="aborted", reason="no result produced")
    if out.get("status") != "ok":
        return SandboxResult(status="error", reason=out.get("reason", "execution failed"))
    return SandboxResult(status="ok", value=out.get("value"))


@dataclass
class ProcessSandbox:
    """A ``SandboxExecutor`` (see ``investigation/ports.py``): subprocess isolation + limits."""

    timeout_s: float = DEFAULT_CODE_TIMEOUT_S
    cpu_s: int = DEFAULT_CPU_S
    mem_mb: int = DEFAULT_MEM_MB

    def run(self, code: str, context: dict[str, Any] | None = None) -> SandboxResult:
        return run_python_sandboxed(
            code, context, timeout_s=self.timeout_s, cpu_s=self.cpu_s, mem_mb=self.mem_mb
        )
