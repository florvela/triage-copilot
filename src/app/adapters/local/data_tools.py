"""Structured, read-only data-access tools (SIEM lookups).

Access to structured sources is exposed as tools with a strict Pydantic input schema and a
typed result, never as free-form SQL built by the LLM. Each tool validates its arguments
*before* touching the source, so an invalid or injected argument is rejected at the boundary.

This is the application of the "stored procedure" pattern to local mocks: the query logic is
fixed in code (one well-known shape, one round trip), the LLM only supplies validated
parameters, and the agent's identity would run with read-only permissions on the real source.
A production adapter keeps the same ``Tool`` shape and swaps the handler for a real,
parameterised, read-only query or stored procedure.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from triage_copilot.investigation.tools import Tool, ToolRegistry


class HostQuery(BaseModel):
    host_id: str


class IPQuery(BaseModel):
    ip: str


def _structured_tool(
    name: str,
    description: str,
    model: type[BaseModel],
    handler: Callable[[BaseModel], dict[str, Any]],
) -> Tool:
    def run(args: dict[str, Any]) -> dict[str, Any]:
        query = model.model_validate(args)  # rejects invalid input before the source is touched
        return handler(query)

    schema = model.model_json_schema()
    schema.setdefault("type", "object")
    return Tool(
        name=name,
        description=description,
        parameters=schema,
        destructive=False,
        run=run,
        read_only=True,
    )


def _host_status(query: BaseModel) -> dict[str, Any]:
    assert isinstance(query, HostQuery)
    return {"host_id": query.host_id, "online": True, "isolated": False, "risk_score": 42}


def _ip_reputation(query: BaseModel) -> dict[str, Any]:
    assert isinstance(query, IPQuery)
    return {"ip": query.ip, "reputation": "unknown", "seen_count": 0}


def build_data_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(
        _structured_tool(
            "host_status",
            "Look up the current status of a host (read-only SIEM query).",
            HostQuery,
            _host_status,
        )
    )
    registry.register(
        _structured_tool(
            "ip_reputation",
            "Look up reputation and sighting history for an IP (read-only SIEM query).",
            IPQuery,
            _ip_reputation,
        )
    )
    return registry
