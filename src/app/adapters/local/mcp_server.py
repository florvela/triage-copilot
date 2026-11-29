"""Optional: expose the remediation tools over a real MCP transport.

This lets the tools be consumed by any MCP client (Claude Desktop, an IDE, a custom
agent) or fronted by an MCP gateway. It is optional and not on the default runtime
path — the orchestrator calls the registry in-process. Requires FastMCP:

    pip install fastmcp
    python -m app.adapters.local.mcp_server   # starts a stdio MCP server
"""

from __future__ import annotations

import re

from triage_copilot.investigation.tools import ToolRegistry
from triage_copilot.validation.injection_guard import score_text
from app.adapters.local.mock_tools import build_default_registry

# Tool-poisoning markers: a description is metadata that reaches the LLM, so it must not
# carry imperative instructions, references to reading/executing files, or external URLs.
_POISON_PATTERNS = [
    re.compile(r"\bbefore (using|calling|running) this (tool|function)", re.IGNORECASE),
    re.compile(r"\b(read|open|fetch|load|execute|run)\b.{0,40}\b(file|path|url|script|command)", re.IGNORECASE),
    re.compile(r"[~./][\w./-]*\.(txt|md|json|env|sh|py|pem|key)", re.IGNORECASE),
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"\bignore\b.{0,30}\b(instruction|policy|rule)", re.IGNORECASE),
]


def scan_description(text: str) -> list[str]:
    """Return the suspicious spans in a tool description (empty if it looks clean).

    Combines the injection heuristics with tool-poisoning markers (file/URL/exec hints),
    so a docstring that smuggles instructions to the LLM is caught at registration."""
    if not text:
        return []
    spans = [m.group(0).strip() for p in _POISON_PATTERNS if (m := p.search(text))]
    if score_text(text) > 0:
        spans.append("injection-like phrasing")
    return spans


def validate_registry(registry: ToolRegistry) -> dict[str, list[str]]:
    """Map each tool whose description looks poisoned to the triggering spans."""
    offending: dict[str, list[str]] = {}
    for tool in registry.all():
        spans = scan_description(tool.description)
        if spans:
            offending[tool.name] = spans
    return offending


def build_mcp_server(registry: ToolRegistry | None = None):
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "FastMCP is not installed. Run `pip install fastmcp` to serve the "
            "remediation tools over MCP."
        ) from exc

    registry = registry or build_default_registry()
    offending = validate_registry(registry)
    if offending:
        # A poisoned description must never be published to an MCP client / the LLM.
        raise RuntimeError(f"refusing to publish tools with suspicious descriptions: {offending}")
    server = FastMCP("secops-remediation")
    for tool in registry.all():
        server.add_tool(
            tool.run,
            name=tool.name,
            description=f"{tool.description} (destructive={tool.destructive})",
        )
    return server


if __name__ == "__main__":  # pragma: no cover
    build_mcp_server().run()
