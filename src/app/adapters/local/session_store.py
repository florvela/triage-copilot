"""Local checkpointer backends for session memory (T15).

File-based (one JSON per ``thread_id``) and SQLite backends, both local and dependency-free.
They implement the core ``SessionCheckpointer`` protocol; the in-memory backend ships with the
core module. An external/durable checkpointer could be swapped in behind the same protocol
without touching the orchestrator.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from triage_copilot.config import SessionMemory as SessionMemoryConfig
from triage_copilot.investigation.session_memory import (
    InMemorySessionCheckpointer,
    SessionCheckpointer,
    SessionState,
    SessionTurn,
)


def _safe(thread_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", thread_id) or "_"


def _to_dict(state: SessionState) -> dict:
    return {
        "thread_id": state.thread_id,
        "summary": state.summary,
        "updated_at": state.updated_at,
        "turns": [{"execution_id": t.execution_id, "content": t.content} for t in state.turns],
    }


def _from_dict(data: dict) -> SessionState:
    return SessionState(
        thread_id=data["thread_id"],
        summary=data.get("summary", ""),
        turns=[SessionTurn(t["execution_id"], t["content"]) for t in data.get("turns", [])],
        updated_at=data.get("updated_at", 0.0),
    )


class FileSessionCheckpointer:
    def __init__(self, root: str | Path) -> None:
        self._root = Path(root)

    def _path(self, thread_id: str) -> Path:
        return self._root / f"{_safe(thread_id)}.json"

    def load(self, thread_id: str) -> SessionState | None:
        path = self._path(thread_id)
        if not path.exists():
            return None
        return _from_dict(json.loads(path.read_text(encoding="utf-8")))

    def save(self, state: SessionState) -> None:
        self._root.mkdir(parents=True, exist_ok=True)
        self._path(state.thread_id).write_text(
            json.dumps(_to_dict(state), ensure_ascii=False, indent=2), encoding="utf-8"
        )


class SqliteSessionCheckpointer:
    def __init__(self, db_path: str | Path) -> None:
        self._db = Path(db_path)
        self._db.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self._db) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS sessions "
                "(thread_id TEXT PRIMARY KEY, state TEXT NOT NULL, updated_at REAL)"
            )

    def load(self, thread_id: str) -> SessionState | None:
        with sqlite3.connect(self._db) as conn:
            row = conn.execute(
                "SELECT state FROM sessions WHERE thread_id = ?", (thread_id,)
            ).fetchone()
        return _from_dict(json.loads(row[0])) if row else None

    def save(self, state: SessionState) -> None:
        payload = json.dumps(_to_dict(state), ensure_ascii=False)
        with sqlite3.connect(self._db) as conn:
            conn.execute(
                "INSERT INTO sessions (thread_id, state, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(thread_id) DO UPDATE SET state = excluded.state, "
                "updated_at = excluded.updated_at",
                (state.thread_id, payload, state.updated_at),
            )


def build_session_checkpointer(
    cfg: SessionMemoryConfig, root: str | Path
) -> SessionCheckpointer | None:
    """Pick a backend from config: ``memory`` | ``file`` | ``sqlite``. None when disabled."""
    if not cfg.enabled:
        return None
    base = Path(root) / "sessions"
    if cfg.backend == "memory":
        return InMemorySessionCheckpointer()
    if cfg.backend == "sqlite":
        return SqliteSessionCheckpointer(base / "sessions.db")
    return FileSessionCheckpointer(base)
