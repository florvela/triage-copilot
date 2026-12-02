"""Tool search / discovery endpoint.

With a large tool catalogue it is hard to choose, and similar names induce errors. A discovery step
ranks tools by similarity to the intent and returns only the top-k relevant ones, so fewer (and less
ambiguous) tool schemas reach the agent's context — less noise, fewer tokens, fewer mistakes.

The default scorer is a dependency-light lexical overlap over each tool's name + description. A
``scorer`` can be injected to use embedding similarity instead (reusing ``rag/dense_index.py`` in
production) without changing callers.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from triage_copilot.investigation.tools import Tool, ToolRegistry

Scorer = Callable[[str, Tool], float]


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _lexical_score(intent: str, tool: Tool) -> float:
    intent_tokens = _tokens(intent)
    tool_tokens = _tokens(f"{tool.name} {tool.description}")
    if not intent_tokens or not tool_tokens:
        return 0.0
    return len(intent_tokens & tool_tokens) / len(intent_tokens | tool_tokens)


@dataclass
class ToolMatch:
    tool: Tool
    score: float


def discover_tools(
    registry: ToolRegistry, intent: str, k: int = 3, scorer: Scorer | None = None
) -> list[ToolMatch]:
    """Return the top-k tools most relevant to ``intent`` (relevance > 0 only)."""
    score = scorer or _lexical_score
    matches = [ToolMatch(tool, score(intent, tool)) for tool in registry.all()]
    matches = [m for m in matches if m.score > 0]
    matches.sort(key=lambda m: m.score, reverse=True)
    return matches[:k]


def discovery_registry(
    registry: ToolRegistry, intent: str, k: int = 3, scorer: Scorer | None = None
) -> ToolRegistry:
    """A registry containing only the discovered top-k tools, ready to hand to the agent."""
    filtered = ToolRegistry()
    for match in discover_tools(registry, intent, k, scorer):
        filtered.register(match.tool)
    return filtered
