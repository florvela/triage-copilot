"""Long-term memory (local scratchpad adapter).

Per-user summaries of past investigations, persisted as markdown files in a workspace directory and
retrieved by lexical overlap. Each ``user_id`` gets its own namespace (a subdirectory), so a recall
can only ever read the caller's own memories — the primary cross-user exposure control. A TTL prunes
stale records on access.

This is the minimal "scratchpad" building block from the class; it is not wired into the
orchestrator. A production adapter would reuse the dense index (``rag/dense_index.py``) for
embedding-based recall while keeping the same namespace + TTL contract. See
``docs/LONG_TERM_MEMORY.md``.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from pathlib import Path


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _front_tecnicas(text: str) -> set[str]:
    match = re.search(r"^tecnicas:\s*(.*)$", text, flags=re.MULTILINE)
    if not match:
        return set()
    return {t.strip().lower() for t in match.group(1).split(",") if t.strip()}


@dataclass
class MemoryHit:
    investigation_id: str
    summary: str
    score: float


class ScratchpadMemory:
    def __init__(self, root: str | Path, ttl_seconds: float | None = None) -> None:
        self._root = Path(root)
        self._ttl = ttl_seconds

    def _user_dir(self, user_id: str) -> Path:
        # Namespacing is structural: a user id maps to its own subdirectory and nothing reads
        # across subdirectories. Sanitised so a crafted id cannot escape the workspace.
        safe = re.sub(r"[^A-Za-z0-9_-]", "_", user_id) or "_"
        return self._root / safe

    def remember(
        self, user_id: str, investigation_id: str, summary: str, tecnicas: list[str] | None = None
    ) -> Path:
        self._prune(user_id)
        user_dir = self._user_dir(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)
        safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", investigation_id)
        path = user_dir / f"{safe_id}.md"
        front = ",".join(tecnicas or [])
        path.write_text(f"---\ntecnicas: {front}\n---\n{summary}\n", encoding="utf-8")
        return path

    def recall(
        self,
        user_id: str,
        query: str,
        k: int = 3,
        tecnicas: list[str] | None = None,
        technique_boost: float = 0.25,
    ) -> list[MemoryHit]:
        self._prune(user_id)
        user_dir = self._user_dir(user_id)
        if not user_dir.exists():
            return []
        q_tokens = _tokens(query)
        q_tecnicas = {t.strip().lower() for t in (tecnicas or []) if t.strip()}
        hits: list[MemoryHit] = []
        for path in user_dir.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            doc_tokens = _tokens(text)
            if not doc_tokens:
                continue
            overlap = len(q_tokens & doc_tokens)
            score = overlap / len(q_tokens | doc_tokens) if (q_tokens or doc_tokens) else 0.0
            # Technique-aware boost (opt-in): a shared MITRE technique is a strong signal of an
            # analogous case even when the lexical overlap is weak. Default path (no tecnicas)
            # leaves the score untouched.
            shared = q_tecnicas & _front_tecnicas(text) if q_tecnicas else set()
            score += technique_boost * len(shared)
            if score > 0:
                hits.append(MemoryHit(path.stem, text.split("---\n", 2)[-1].strip(), score))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]

    def _prune(self, user_id: str) -> None:
        if self._ttl is None:
            return
        user_dir = self._user_dir(user_id)
        if not user_dir.exists():
            return
        cutoff = time.time() - self._ttl
        for path in user_dir.glob("*.md"):
            if path.stat().st_mtime < cutoff:
                path.unlink()
