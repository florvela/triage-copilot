"""Role-based tool access control (local AI/MCP gateway pattern).

Which response tools a user may reach is decided **outside the LLM**, by role, before the tools are
ever handed to the agent. This is a contract between systems — a data-driven allow-list — so a
prompt injection cannot elevate privilege: a tool a role is not granted is simply absent from the
registry that role's agent receives, and never reaches the system prompt. Deny-by-default: an
unknown role gets no tools.

This local adapter stands in for an AI gateway (LiteLLM / an MCP gateway) that would also centralise
authentication, provider routing, guardrails and observability.
"""

from __future__ import annotations

import os

from triage_copilot.investigation.tools import ToolRegistry

# Role -> set of tool names exposed to that role. Destructive tools are granted only to a responder.
ROLE_TOOLS: dict[str, set[str]] = {
    "viewer": set(),  # read-only: no response tools at all
    "analyst": {"create_ticket", "notify"},  # non-destructive triage actions only
    "responder": {
        "create_ticket",
        "notify",
        "block_ip",
        "revoke_sessions",
        "disable_credential",
        "isolate_host",
        "enable_credential",
        "unblock_ip",
        "restore_sessions",
        "release_host",
    },
}


def allowed_tools_for_role(role: str, policy: dict[str, set[str]] | None = None) -> set[str]:
    if policy is None:
        policy = ROLE_TOOLS
    return set(policy.get(role, set()))


def configured_remediation_role() -> str:
    """Return the operator-configured role for this local process."""
    return os.getenv("REMEDIATION_ROLE", "analyst").strip()


def filter_registry_for_role(
    registry: ToolRegistry, role: str, policy: dict[str, set[str]] | None = None
) -> ToolRegistry:
    """Return a new registry exposing only the tools the role is granted (deny-by-default)."""
    allowed = allowed_tools_for_role(role, policy)
    filtered = ToolRegistry()
    for tool in registry.all():
        if tool.name in allowed:
            filtered.register(tool)
    return filtered
