"""Short-term (session) memory with a checkpointer.

The investigation pipeline is single-shot per alert; this adds continuity across turns of the
same *session* (an analyst asking follow-up questions about the same alert). State is persisted
per ``thread_id`` through a :class:`SessionCheckpointer`, so a later turn resumes with the context
of the earlier ones instead of recomputing from scratch.

When the accumulated history approaches a token budget it is *compacted* (summary/compaction),
not blindly truncated, so earlier context survives in condensed form. The compaction can call a
summarizer (the run's LLM); without one it falls back to a deterministic trim.

Backends live in the app layer (``app/adapters/local/session_store.py``): an in-memory one for
tests ships here; file/SQLite ones are adapters. See ``docs/SESSION_MEMORY.md``.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from triage_copilot.config import SessionMemory as SessionMemoryConfig


def approx_tokens(text: str) -> int:
    # Word-ish count: a dependency-free proxy for the context-window budget.
    return len(re.findall(r"\S+", text or ""))


@dataclass
class SessionTurn:
    execution_id: str
    content: str


@dataclass
class SessionState:
    thread_id: str
    summary: str = ""
    turns: list[SessionTurn] = field(default_factory=list)
    updated_at: float = 0.0

    def render(self) -> str:
        """The prior-context block carried into a later turn (summary + verbatim turns)."""
        parts: list[str] = []
        if self.summary:
            parts.append(f"Summary of earlier turns:\n{self.summary}")
        for turn in self.turns:
            parts.append(f"[{turn.execution_id}] {turn.content}")
        return "\n\n".join(parts).strip()


@runtime_checkable
class SessionCheckpointer(Protocol):
    def load(self, thread_id: str) -> SessionState | None: ...
    def save(self, state: SessionState) -> None: ...


class InMemorySessionCheckpointer:
    """Process-local checkpointer. State is lost when the process exits."""

    def __init__(self) -> None:
        self._states: dict[str, SessionState] = {}

    def load(self, thread_id: str) -> SessionState | None:
        return self._states.get(thread_id)

    def save(self, state: SessionState) -> None:
        self._states[state.thread_id] = state


def _trim(text: str, max_tokens: int) -> str:
    words = re.findall(r"\S+", text or "")
    if len(words) <= max_tokens:
        return text.strip()
    return " ".join(words[:max_tokens]).strip()


def compact(
    state: SessionState,
    max_tokens: int,
    recent_turns: int,
    summarizer: Callable[[str], str] | None = None,
) -> SessionState:
    """Fold old turns into the running summary once the rendered state exceeds ``max_tokens``.

    The most recent ``recent_turns`` are kept verbatim; everything older is summarized (via
    ``summarizer`` when given, else trimmed). Compaction, not blind truncation, so distant
    context is condensed rather than dropped.
    """
    if max_tokens <= 0 or approx_tokens(state.render()) <= max_tokens:
        return state
    cut = len(state.turns) - recent_turns if recent_turns > 0 else len(state.turns)
    cut = max(cut, 0)
    old = state.turns[:cut]
    keep = state.turns[cut:]
    if not old:
        return state
    folded = "\n".join(
        [p for p in [state.summary] if p] + [f"[{t.execution_id}] {t.content}" for t in old]
    )
    if summarizer is not None:
        try:
            new_summary = summarizer(folded) or _trim(folded, max_tokens // 2)
        except Exception:
            new_summary = _trim(folded, max_tokens // 2)
    else:
        new_summary = _trim(folded, max_tokens // 2)
    return SessionState(
        thread_id=state.thread_id,
        summary=new_summary.strip(),
        turns=keep,
        updated_at=time.time(),
    )


def load_context(
    checkpointer: SessionCheckpointer | None, session_id: str | None, cfg: SessionMemoryConfig
) -> str:
    """Prior-session context for the report prompt, or ``""`` when session memory is off/empty."""
    if checkpointer is None or not session_id or not cfg.enabled:
        return ""
    state = checkpointer.load(session_id)
    if state is None:
        return ""
    return state.render()


def record_turn(
    checkpointer: SessionCheckpointer | None,
    session_id: str | None,
    cfg: SessionMemoryConfig,
    execution_id: str,
    content: str,
    summarizer: Callable[[str], str] | None = None,
) -> bool:
    """Append this turn to the session, compact if over budget, and persist. Returns whether saved."""
    if checkpointer is None or not session_id or not cfg.enabled:
        return False
    state = checkpointer.load(session_id) or SessionState(thread_id=session_id)
    state.turns.append(SessionTurn(execution_id=execution_id, content=content.strip()))
    state.updated_at = time.time()
    state = compact(
        state,
        cfg.max_context_tokens,
        cfg.recent_turns,
        summarizer if cfg.summarize else None,
    )
    checkpointer.save(state)
    return True
