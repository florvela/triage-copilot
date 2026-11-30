"""Mocked remediation tools (local adapter).

Each tool returns a simulated result instead of touching any real system, which is
enough to demonstrate the agent + approval + MCP flow. A production adapter under
``app/adapters/prod`` would register tools that call the real response APIs while
keeping the same ``ToolRegistry`` shape.
"""

from __future__ import annotations

from typing import Any

from triage_copilot.investigation.tools import Tool, ToolRegistry


def _object_schema(**properties: dict[str, str]) -> dict[str, Any]:
    """Minimal JSON-schema object; every listed property is required."""
    return {
        "type": "object",
        "properties": {name: {"type": "string", "description": desc} for name, desc in properties.items()},
        "required": list(properties),
    }


def _simulate(action: str, args: dict[str, Any]) -> dict[str, Any]:
    """Return a simulated result; no real system is touched."""
    return {"status": "simulated", "action": action, "args": args}


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="disable_credential",
            description="Disable a compromised credential or access key so it can no longer be used.",
            parameters=_object_schema(
                principal="identity that owns the credential",
                credential_id="id of the key or credential to disable",
            ),
            destructive=True,
            run=lambda args: _simulate("disable_credential", args),
        )
    )
    registry.register(
        Tool(
            name="block_ip",
            description="Block a source IP address at the firewall or perimeter.",
            parameters=_object_schema(
                ip="source IP address to block",
                duration_hours="how long to block it (hours)",
            ),
            destructive=True,
            run=lambda args: _simulate("block_ip", args),
        )
    )
    registry.register(
        Tool(
            name="revoke_sessions",
            description="Revoke all active sessions for an identity to invalidate stolen tokens.",
            parameters=_object_schema(principal="identity whose sessions to revoke"),
            destructive=True,
            run=lambda args: _simulate("revoke_sessions", args),
        )
    )
    registry.register(
        Tool(
            name="isolate_host",
            description="Isolate a host from the network to stop a threat from spreading.",
            parameters=_object_schema(host_id="identifier of the host to isolate"),
            destructive=True,
            run=lambda args: _simulate("isolate_host", args),
        )
    )
    # Compensating (recovery) tools used by the saga rollback. They undo a destructive
    # action and are themselves non-destructive; here they are simulated like the rest.
    registry.register(
        Tool(
            name="enable_credential",
            description="Re-enable a credential previously disabled, reversing a disable_credential action.",
            parameters=_object_schema(
                principal="identity that owns the credential",
                credential_id="id of the key or credential to re-enable",
            ),
            destructive=False,
            run=lambda args: _simulate("enable_credential", args),
        )
    )
    registry.register(
        Tool(
            name="unblock_ip",
            description="Unblock a source IP previously blocked, reversing a block_ip action.",
            parameters=_object_schema(ip="source IP address to unblock"),
            destructive=False,
            run=lambda args: _simulate("unblock_ip", args),
        )
    )
    registry.register(
        Tool(
            name="restore_sessions",
            description="Restore session access for an identity, reversing a revoke_sessions action.",
            parameters=_object_schema(principal="identity whose session access to restore"),
            destructive=False,
            run=lambda args: _simulate("restore_sessions", args),
        )
    )
    registry.register(
        Tool(
            name="release_host",
            description="Release a host from network isolation, reversing an isolate_host action.",
            parameters=_object_schema(host_id="identifier of the host to release"),
            destructive=False,
            run=lambda args: _simulate("release_host", args),
        )
    )
    registry.register(
        Tool(
            name="create_ticket",
            description="Open an incident ticket to track the investigation and response.",
            parameters=_object_schema(
                title="short ticket title",
                severity="incident severity (e.g. low, medium, high, critical)",
            ),
            destructive=False,
            run=lambda args: _simulate("create_ticket", args),
        )
    )
    registry.register(
        Tool(
            name="notify",
            description="Send a notification to a team or channel.",
            parameters=_object_schema(
                channel="team or channel to notify",
                message="message to send",
            ),
            destructive=False,
            run=lambda args: _simulate("notify", args),
        )
    )
    return registry
