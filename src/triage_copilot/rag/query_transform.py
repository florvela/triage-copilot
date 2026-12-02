"""Pre-retrieval query transformation: rewriting, decomposition and HyDE.

A naive retriever searches with the raw subquestion, which is often vague ("is this
suspicious?"). Working the query first improves recall:

- rewriting — reformulate the query into a denser search string (rewrite-retrieve-read).
- decomposition — split a broad query into atomic sub-queries (multi-hop / multi-query).
- HyDE — generate a hypothetical answer passage with the LLM and search with it, so the
  dense branch matches document-shaped text instead of a terse question.

Each produces extra query strings; the caller runs retrieval for all of them and fuses
the ranked lists. With every flag off the original query is returned verbatim, so the
retrieval path is unchanged. The LLM is injected and stubbed in tests.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from triage_copilot.config import QueryTransform
from triage_copilot.llm.client import LLMUnavailable

logger = logging.getLogger(__name__)

REWRITE_SYSTEM = (
    "You rewrite a SOC analyst's search query to maximise document retrieval. "
    "Return one line: a keyword-dense reformulation, no preamble, no quotes."
)
DECOMPOSE_SYSTEM = (
    "You split a security question into atomic, independently searchable sub-queries. "
    "Output strict JSON only."
)
HYDE_SYSTEM = (
    "You write a short, factual passage as if copied from a security runbook that would "
    "answer the query. 2-3 sentences, no preamble."
)


def _dedup(items: list[str]) -> list[str]:
    seen: list[str] = []
    for item in items:
        value = item.strip()
        if value and value not in seen:
            seen.append(value)
    return seen


@dataclass
class QueryTransformer:
    """Expand one retrieval query into several, per the configured flags."""

    cfg: QueryTransform
    llm: object | None = None

    def expand(self, query: str) -> list[str]:
        if self.llm is None or not self.cfg.enabled:
            return [query]
        queries = [query]
        if self.cfg.rewrite:
            rewritten = self._rewrite(query)
            if rewritten:
                queries[0] = rewritten
        if self.cfg.decompose:
            queries.extend(self._decompose(query))
        if self.cfg.hyde:
            doc = self._hyde(query)
            if doc:
                queries.append(doc)
        expanded = _dedup(queries)
        if expanded != [query]:
            logger.info("query transform: %r -> %d queries", query, len(expanded))
            for i, q in enumerate(expanded):
                logger.info("  [%d] %s", i, q)
        return expanded

    def _rewrite(self, query: str) -> str:
        try:
            out = self.llm.generate(f"Rewrite this query:\n{query}", system=REWRITE_SYSTEM)
        except LLMUnavailable:
            return ""
        return out.strip().splitlines()[0].strip() if out else ""

    def _decompose(self, query: str) -> list[str]:
        prompt = (
            "Split this question into up to "
            f"{self.cfg.max_subqueries} atomic sub-queries.\n"
            f"Question: {query}\n"
            'Return JSON: {"subqueries": ["..."]}'
        )
        try:
            data = self.llm.generate_json(prompt, system=DECOMPOSE_SYSTEM)
        except (LLMUnavailable, ValueError, KeyError, TypeError):
            return []
        subs = [str(q).strip() for q in (data.get("subqueries") or []) if str(q).strip()]
        return subs[: self.cfg.max_subqueries]

    def _hyde(self, query: str) -> str:
        try:
            out = self.llm.generate(f"Query: {query}", system=HYDE_SYSTEM)
        except LLMUnavailable:
            return ""
        return out.strip() if out else ""
