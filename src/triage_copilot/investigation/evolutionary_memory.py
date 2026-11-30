"""Evolutionary cross-investigation memory (T10).

Each closed investigation is distilled into a compact record (MITRE technique(s), key entities,
the triage decision and the actions taken) and persisted per user. Before a new investigation
the agent recalls analogous past cases — matched by technique + lexical similarity — and can cite
them instead of recomputing from scratch. The layer is *evolutionary*: adding a case appends one
record, it never reindexes the whole store.

Built on the per-user scratchpad (``app/adapters/local/memory_store.py``), reused behind the
``InvestigationMemoryPort`` so a graph- or vector-backed store can replace it later. Integrated as
optional additional context, default OFF. See ``docs/EVOLUTIONARY_MEMORY.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from triage_copilot.config import InvestigationMemory as InvestigationMemoryConfig


@dataclass
class MemoryRecall:
    context: str = ""
    case_ids: list[str] = field(default_factory=list)


@runtime_checkable
class InvestigationMemoryPort(Protocol):
    def remember(
        self, user_id: str, investigation_id: str, summary: str, tecnicas: list[str] | None = None
    ) -> Any: ...

    def recall(
        self,
        user_id: str,
        query: str,
        k: int = 3,
        tecnicas: list[str] | None = None,
        technique_boost: float = 0.25,
    ) -> list[Any]: ...


def _entities(alert: dict) -> list[str]:
    """Example host/user/object entities pulled from the matched event, for recall and citation."""
    event = alert.get("matched_event", {}) or {}
    candidates = [
        event.get("src_endpoint") or event.get("hostname") or event.get("device"),
        event.get("user") or event.get("username") or event.get("actor"),
        event.get("object_type"),
        event.get("activity_name"),
    ]
    out: list[str] = []
    for value in candidates:
        text = str(value).strip()
        if text and text != "-" and text not in out:
            out.append(text)
    return out


def _query(alert: dict) -> str:
    parts = [alert.get("description", ""), " ".join(alert.get("mitre_techniques", []) or [])]
    parts.extend(_entities(alert))
    return " ".join(p for p in parts if p).strip()


class EvolutionaryMemory:
    def __init__(self, store: InvestigationMemoryPort, cfg: InvestigationMemoryConfig) -> None:
        self._store = store
        self._cfg = cfg

    @property
    def enabled(self) -> bool:
        return self._cfg.enabled

    def recall_similar(self, user_id: str | None, alert: dict) -> MemoryRecall:
        """Analogous prior cases as an advisory context block, or empty when none/off."""
        if not self._cfg.enabled or not user_id:
            return MemoryRecall()
        hits = self._store.recall(
            user_id,
            _query(alert),
            k=self._cfg.k,
            tecnicas=alert.get("mitre_techniques") or None,
            technique_boost=self._cfg.technique_boost,
        )
        if not hits:
            return MemoryRecall()
        lines = [f"- [case:{h.investigation_id}] (similarity {h.score:.2f}) {h.summary}" for h in hits]
        return MemoryRecall(context="\n".join(lines), case_ids=[h.investigation_id for h in hits])

    def record_investigation(
        self,
        user_id: str | None,
        execution_id: str,
        alert: dict,
        *,
        decision: str = "",
        confidence: float = 0.0,
        actions: list[str] | None = None,
        gist: str = "",
    ) -> bool:
        """Persist one closed case. Returns whether it was stored."""
        if not self._cfg.enabled or not user_id:
            return False
        tecnicas = alert.get("mitre_techniques") or []
        entities = _entities(alert)
        action_line = "; ".join(actions or []) or "(none)"
        summary = (
            f"severity={alert.get('severity')} techniques={', '.join(tecnicas) or '-'}\n"
            f"entities: {', '.join(entities) or '-'}\n"
            f"decision={decision or '-'} confidence={confidence:.2f}\n"
            f"actions: {action_line}\n"
            f"{gist.strip()}"
        ).strip()
        self._store.remember(user_id, execution_id, summary, tecnicas=tecnicas)
        return True
