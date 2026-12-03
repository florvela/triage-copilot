"""Route the remediation tools through a real MCP server (opt-in).

With ``REMEDIATION_VIA_MCP=1`` the orchestrator's tool registry is backed by an MCP client
that spawns ``app.adapters.local.mcp_server`` over stdio and runs every tool call as an MCP
round trip, instead of calling the in-process registry. The tools still simulate their
effects; only the transport changes. Default off: the in-process registry is used and nothing
is spawned.

The MCP client is async; the orchestrator is synchronous. A background thread owns an event
loop that keeps one ``ClientSession`` alive for the whole investigation, and each ``run`` call
is dispatched onto it and awaited synchronously.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import threading
from typing import Any

from triage_copilot.investigation.tools import Tool, ToolRegistry


def _parse_result(result: Any) -> dict[str, Any]:
    """Turn an MCP ``CallToolResult`` back into the tool's dict payload."""
    if getattr(result, "isError", False):
        raise RuntimeError("MCP server rejected the tool call")
    structured = getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        # FastMCP wraps a non-model return under a single "result" key.
        if set(structured) == {"result"} and isinstance(structured["result"], dict):
            return structured["result"]
        return structured
    for item in getattr(result, "content", None) or []:
        text = getattr(item, "text", None)
        if text:
            try:
                return json.loads(text)
            except (ValueError, TypeError):
                return {"status": "ok", "raw": text}
    return {"status": "unknown"}


class McpToolBridge:
    """Keeps one stdio MCP client session alive on a background event loop."""

    def __init__(self) -> None:
        self._loop = asyncio.new_event_loop()
        self._ready = threading.Event()
        self._stop: asyncio.Event | None = None
        self._session: Any = None
        self._error: BaseException | None = None
        self.tools_meta: list[Any] = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        self._ready.wait()
        if self._error is not None:
            raise RuntimeError(f"could not start MCP client bridge: {self._error}") from self._error

    def _run(self) -> None:
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._serve())
        finally:
            self._loop.close()

    async def _serve(self) -> None:
        try:
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client

            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "app.adapters.local.mcp_server"],
                env=dict(os.environ),
            )
            self._stop = asyncio.Event()
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    listed = await session.list_tools()
                    self.tools_meta = list(listed.tools)
                    self._session = session
                    self._ready.set()
                    await self._stop.wait()
        except BaseException as exc:  # noqa: BLE001 - surface any startup failure to start()
            self._error = exc
            self._ready.set()

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        # The server exposes each tool as a single ``args`` object (see mcp_server.py).
        future = asyncio.run_coroutine_threadsafe(
            self._session.call_tool(name, {"args": args}), self._loop
        )
        return _parse_result(future.result())

    def stop(self) -> None:
        if self._stop is not None and not self._loop.is_closed():
            self._loop.call_soon_threadsafe(self._stop.set)
        self._thread.join(timeout=5)


def build_mcp_registry() -> tuple[ToolRegistry, McpToolBridge]:
    """Build a registry whose tools execute over MCP. Caller must ``stop()`` the bridge."""
    bridge = McpToolBridge()
    bridge.start()
    registry = ToolRegistry()
    for meta in bridge.tools_meta:
        description = meta.description or ""
        # Fail safe: only an explicit "destructive=False" skips the approval gate; anything
        # ambiguous is treated as destructive so it still requires human approval.
        destructive = "destructive=False" not in description
        parameters = getattr(meta, "inputSchema", None) or {"type": "object", "properties": {}}

        def _runner(args: dict[str, Any], _name: str = meta.name) -> dict[str, Any]:
            return bridge.call(_name, args)

        registry.register(
            Tool(
                name=meta.name,
                description=description,
                parameters=parameters,
                destructive=destructive,
                run=_runner,
            )
        )
    return registry, bridge
