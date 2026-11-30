"""Global map-reduce answering with utility scoring (T06).

The global answer uses the community summaries:

- MAP:    for each community summary, the LLM produces a partial answer and scores its
          usefulness 0-100; partials scoring 0 are discarded.
- REDUCE: the surviving partials are ordered by score and concatenated up to the token
          limit, then synthesised into one answer.

The LLM is injected and stubbed in tests. All intermediate scores are recorded.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from triage_copilot.graph.summaries import CommunitySummary
from triage_copilot.llm.client import LLMUnavailable
from triage_copilot.prompts.graph_summary import (
    MAP_SYSTEM,
    REDUCE_SYSTEM,
    map_prompt,
    reduce_prompt,
)


@dataclass
class PartialAnswer:
    community_id: int
    answer: str
    score: int


@dataclass
class GlobalAnswer:
    answer: str
    partials: list[PartialAnswer] = field(default_factory=list)
    scores: dict[int, int] = field(default_factory=dict)


def _clamp_score(value: object) -> int:
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return 0


def _approx_tokens(text: str) -> int:
    return len(text.split())


def global_answer(
    query: str,
    summaries: dict[int, CommunitySummary],
    llm: object,
    token_limit: int = 1500,
) -> GlobalAnswer:
    partials: list[PartialAnswer] = []
    scores: dict[int, int] = {}

    for cid, summary in sorted(summaries.items()):
        try:
            data = llm.generate_json(map_prompt(query, summary.text), system=MAP_SYSTEM)
        except (LLMUnavailable, ValueError, KeyError, TypeError):
            continue
        score = _clamp_score((data or {}).get("score"))
        answer = str((data or {}).get("answer", "")).strip()
        scores[cid] = score
        if score > 0 and answer:  # discard useless partials
            partials.append(PartialAnswer(community_id=cid, answer=answer, score=score))

    partials.sort(key=lambda p: (-p.score, p.community_id))

    kept: list[str] = []
    budget = token_limit
    for partial in partials:
        cost = _approx_tokens(partial.answer)
        if budget - cost < 0:
            break
        kept.append(partial.answer)
        budget -= cost

    if not kept:
        return GlobalAnswer(answer="", partials=partials, scores=scores)

    try:
        final = llm.generate(reduce_prompt(query, kept), system=REDUCE_SYSTEM).strip()
    except LLMUnavailable:
        final = "\n\n".join(kept)
    return GlobalAnswer(answer=final, partials=partials, scores=scores)
