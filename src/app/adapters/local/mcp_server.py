"""Optional: expose the remediation tools over a real MCP transport.

This lets the tools be consumed by any MCP client (a desktop app, an IDE, a custom
agent) or fronted by an MCP gateway. It is optional and not on the default runtime
path — the orchestrator calls the registry in-process unless REMEDIATION_VIA_MCP is
set. Requires the MCP SDK (FastMCP lives in ``mcp.server.fastmcp`` in mcp 1.x; mcp 2.x
renamed it, so pin below 2):

    pip install "mcp<2"
    python -m app.adapters.local.mcp_server   # starts a stdio MCP server
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from triage_copilot.investigation.tools import ToolRegistry
from triage_copilot.validation.injection_guard import score_text
from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.tool_access import configured_remediation_role, filter_registry_for_role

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


# Resources (app-controlled, read-only): the security corpus. Each markdown document is exposed
# under a stable URI so an MCP client can read — but not mutate — the knowledge base.
def list_resources(corpus_dir: str | Path = "corpus") -> list[dict[str, str]]:
    base = Path(corpus_dir)
    resources: list[dict[str, str]] = []
    for path in sorted(base.rglob("*.md")):
        rel = path.relative_to(base).as_posix()
        resources.append(
            {
                "uri": f"corpus://{rel}",
                "name": path.stem,
                "description": f"Read-only security corpus document: {rel}",
                "mime_type": "text/markdown",
            }
        )
    return resources


# Prompts (user-controlled): interaction templates for the triage workflow.
_TRIAGE_PROMPTS: list[dict[str, str]] = [
    {
        "name": "investigate_siem_alert",
        "description": "Investigate a structured SIEM alert and produce a grounded, cited report.",
        "template": (
            "Investigate the following SIEM alert. Retrieve supporting evidence from the security "
            "corpus, decide whether the matched event is suspicious given its fields, and produce "
            "a grounded report citing sources.\n\nAlert:\n{alert}"
        ),
    },
    {
        "name": "propose_response_plan",
        "description": "Given an alert and its investigation report, propose response actions.",
        "template": (
            "Given the alert and its investigation report, propose response actions using only the "
            "registered tools. Destructive actions must be left for human approval.\n\n"
            "Report:\n{report}"
        ),
    },
]


def list_prompts() -> list[dict[str, str]]:
    return list(_TRIAGE_PROMPTS)


def describe_server(
    registry: ToolRegistry | None = None, corpus_dir: str | Path = "corpus"
) -> dict[str, list[Any]]:
    """The three MCP categories this server exposes: Tools, Resources and Prompts."""
    registry = filter_registry_for_role(
        registry if registry is not None else build_default_registry(), configured_remediation_role()
    )
    return {
        "tools": registry.schemas(),
        "resources": list_resources(corpus_dir),
        "prompts": list_prompts(),
    }


def build_mcp_server(registry: ToolRegistry | None = None, corpus_dir: str | Path = "corpus"):
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "The MCP SDK is not installed (or is mcp 2.x, which moved FastMCP). "
            'Run `pip install "mcp<2"` to serve the remediation tools over MCP.'
        ) from exc

    # FastMCP dispatches only registered handlers. Apply the server's role even
    # when a client calls a tool by name without listing the catalog first.
    registry = filter_registry_for_role(
        registry if registry is not None else build_default_registry(), configured_remediation_role()
    )
    offending = validate_registry(registry)
    if offending:
        # A poisoned description must never be published to an MCP client / the LLM.
        raise RuntimeError(f"refusing to publish tools with suspicious descriptions: {offending}")
    server = FastMCP("secops-remediation")
    for tool in registry.all():
        # FastMCP infers the schema from ``tool.run(args)``, so each tool takes a single
        # object argument ``args`` holding the tool's own fields (``{"ip": ...}``). Clients
        # call it as ``call_tool(name, {"args": {...}})``.
        server.add_tool(
            tool.run,
            name=tool.name,
            description=f"{tool.description} (destructive={tool.destructive})",
        )
    # Resources (read-only corpus) and Prompts (triage templates). Guarded because the exact
    # FastMCP registration API varies across versions; the tools above are the critical path.
    try:
        base = Path(corpus_dir)
        for res in list_resources(corpus_dir):
            rel = res["uri"].removeprefix("corpus://")

            def _reader(path: Path = base / rel) -> str:
                return path.read_text(encoding="utf-8")

            server.resource(res["uri"], name=res["name"], description=res["description"])(_reader)
        for prompt in list_prompts():
            server.add_prompt(prompt["template"], name=prompt["name"], description=prompt["description"])
    except Exception:  # pragma: no cover - optional MCP API differences
        pass
    return server


if __name__ == "__main__":  # pragma: no cover
    build_mcp_server().run()
