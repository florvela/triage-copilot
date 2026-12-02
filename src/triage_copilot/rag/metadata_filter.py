from __future__ import annotations

import re
from collections.abc import Iterable

from triage_copilot.investigation.models import Chunk

_VERSION_NUM = re.compile(r"(\d+(?:\.\d+)?)")
# MITRE technique id, e.g. T1078 or T1078.004.
_TECHNIQUE = re.compile(r"\bT\d{4}(?:\.\d{3})?\b")


def infer_tecnicas(text: str) -> list[str]:
    """Rules/keyword filter strategy: extract MITRE technique ids from free text.

    Complements the explicit filter (the alert's ``mitre_techniques``) for cases where
    the technique is only mentioned in prose. Order-preserving and de-duplicated.
    """
    seen: dict[str, None] = {}
    for match in _TECHNIQUE.finditer(text or ""):
        seen.setdefault(match.group(0), None)
    return list(seen)


def allowed_ids(
    chunks: Iterable[Chunk],
    tecnicas: list[str] | None = None,
    fuentes: list[str] | None = None,
) -> set[str]:
    tecnicas_set = set(tecnicas) if tecnicas else None
    fuentes_set = set(fuentes) if fuentes else None

    allowed: set[str] = set()
    for chunk in chunks:
        if tecnicas_set is not None and not (set(chunk.tecnicas) & tecnicas_set):
            continue
        if fuentes_set is not None and chunk.metadata.get("fuente") not in fuentes_set:
            continue
        allowed.add(chunk.id)
    return allowed


def version_rank(version: str) -> float:
    match = _VERSION_NUM.search(version or "")
    return float(match.group(1)) if match else 0.0


def break_ties_by_version(ranked: list[tuple[Chunk, float]]) -> list[tuple[Chunk, float]]:
    """Re-sort scored chunks by score, breaking exact ties toward the newer version.

    Relevance score stays the primary key; among equivalent chunks the more recent
    version/vigencia wins, so an outdated runbook is not surfaced as current.
    """
    return sorted(
        ranked,
        key=lambda pair: (pair[1], version_rank(pair[0].metadata.get("version", ""))),
        reverse=True,
    )
