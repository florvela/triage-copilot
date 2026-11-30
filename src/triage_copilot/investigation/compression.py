"""Context compression for evidence handed between agents.

The investigator collects chunks across many subquestions; concatenating all of them raw
fills the context window and degrades quality. Before the report/judge handoff the evidence
is compressed: exact duplicates and repeated ``doc_id`` are dropped (keeping the
highest-scoring chunk per document), then the top chunks are kept within a token budget.
Each kept item is the whole ``ScoredChunk``, so its ``doc_id``/citation is preserved.
"""

from __future__ import annotations

from collections.abc import Sequence

from triage_copilot.rag.hybrid import ScoredChunk


def approx_tokens(text: str) -> int:
    """Rough token estimate (~4 chars/token), enough to enforce a budget locally."""
    return max(1, len(text) // 4)


def _dedup_by_doc(scored: Sequence[ScoredChunk]) -> list[ScoredChunk]:
    best: dict[str, ScoredChunk] = {}
    for item in scored:
        current = best.get(item.chunk.doc_id)
        if current is None or item.score > current.score:
            best[item.chunk.doc_id] = item
    return sorted(best.values(), key=lambda s: s.score, reverse=True)


def compress_evidence(
    scored: Sequence[ScoredChunk], token_budget: int, max_chunks: int | None = None
) -> list[ScoredChunk]:
    """Return a de-duplicated, budget-bounded subset of the evidence (highest score first)."""
    unique = _dedup_by_doc(scored)
    kept: list[ScoredChunk] = []
    used = 0
    for item in unique:
        if max_chunks is not None and len(kept) >= max_chunks:
            break
        cost = approx_tokens(item.chunk.text)
        if kept and token_budget > 0 and used + cost > token_budget:
            continue
        kept.append(item)
        used += cost
    return kept
