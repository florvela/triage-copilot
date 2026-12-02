"""Event-driven trigger primitive (local).

An asynchronous, event-based step separates ingestion/triggering from the synchronous agent
pipeline. A scheduler loop calls :func:`scan_new_files` against a watched folder and, for each new or
modified file, enqueues work downstream — an investigation when a new alert JSON is dropped, or a
corpus re-index when a document changes. Re-indexing is incremental: the dense index skips
re-encoding unchanged chunks via its fingerprinted cache (``rag/dense_index.py``).

This is the dependency-light "script/CLI + scheduler" path discussed in ``docs/EVENT_WORKFLOWS.md``;
it carries no runtime dependency on the agent pipeline, so it stays a thin, testable trigger.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ScanResult:
    new_files: list[Path]
    cursor: float  # max mtime seen; pass back as `since` on the next scan


def scan_new_files(directory: str | Path, since: float = 0.0, pattern: str = "*") -> ScanResult:
    """Return files under ``directory`` modified after ``since``, plus the new cursor."""
    base = Path(directory)
    new: list[Path] = []
    cursor = since
    if base.exists():
        for path in sorted(base.rglob(pattern)):
            if not path.is_file():
                continue
            mtime = path.stat().st_mtime
            if mtime > since:
                new.append(path)
            cursor = max(cursor, mtime)
    return ScanResult(new, cursor)
