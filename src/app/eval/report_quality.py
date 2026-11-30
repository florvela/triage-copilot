"""Offline quality metrics for the generated report.

These answer "is the report grounded and does it actually address the investigation?":

- citation accuracy — every cited chunk id resolves to a chunk that was retrieved
  (no dangling / hallucinated citations). Fully deterministic.
- subquestion coverage — fraction of the planner's subquestions the report addresses.
- answer relevance — lexical overlap between a subquestion and the report (a cheap,
  deterministic proxy for whether the report is on-topic).
- faithfulness — fraction of the report's factual claims supported by the cited
  evidence, scored by a local LLM-as-judge with a fixed rubric. The LLM call does NOT
  run in the test suite; the function is unit-tested with a stubbed judge.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence

_CITATION_RE = re.compile(r"\[([^\]]+)\]")
_WORD_RE = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    "the a an and or of to in on for is are was were be this that it its with as at by from".split()
)


def extract_cited_ids(report: str) -> list[str]:
    """Pull the bracketed [ ... ] citation markers out of a report, de-duplicated."""
    seen: list[str] = []
    for match in _CITATION_RE.findall(report):
        marker = match.strip()
        if marker and marker not in seen:
            seen.append(marker)
    return seen


def resolve_citations(cited_ids: Sequence[str], retrieved_ids: Sequence[str]) -> dict:
    """Citation accuracy: share of citations that resolve to a retrieved chunk/source.

    A report with no citations scores 1.0 (nothing to resolve). ``dangling`` lists any
    citation that points to a chunk that was never retrieved (a hard grounding failure).
    """
    retrieved = set(retrieved_ids)
    resolved = [c for c in cited_ids if c in retrieved]
    dangling = [c for c in cited_ids if c not in retrieved]
    accuracy = 1.0 if not cited_ids else round(len(resolved) / len(cited_ids), 4)
    return {"citation_accuracy": accuracy, "resolved": resolved, "dangling": dangling}


def _tokens(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall(text.lower()) if w not in _STOP and len(w) > 2}


def answer_relevance(question: str, answer: str) -> float:
    """Lexical recall of the question's content words in the answer (0-1 proxy)."""
    q = _tokens(question)
    if not q:
        return 0.0
    return round(len(q & _tokens(answer)) / len(q), 4)


def subquestion_coverage(subquestions: Sequence[str], answer: str, threshold: float = 0.3) -> float:
    """Fraction of subquestions the report addresses (relevance above ``threshold``)."""
    if not subquestions:
        return 1.0
    covered = sum(1 for q in subquestions if answer_relevance(q, answer) >= threshold)
    return round(covered / len(subquestions), 4)


def split_claims(report: str) -> list[str]:
    """Split a report into candidate claim sentences (citation markers stripped)."""
    text = _CITATION_RE.sub("", report)
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip(" -*") for p in parts if len(p.strip(" -*")) > 15]


FAITHFULNESS_SYSTEM = (
    "You verify whether each CLAIM is supported by the EVIDENCE. Output strict JSON only."
)


def faithfulness(claims: Sequence[str], evidence: str, llm) -> float:
    """Fraction of claims supported by the evidence, scored by a local LLM-as-judge.

    Fixed rubric; returns support ratio in [0, 1]. Intended for offline runs — not the
    test suite — so ``llm`` is injected and can be stubbed in tests.
    """
    claims = [c for c in claims if c]
    if not claims:
        return 1.0
    numbered = "\n".join(f"{i}. {c}" for i, c in enumerate(claims))
    prompt = (
        "For each numbered CLAIM, decide if the EVIDENCE supports it (true/false).\n\n"
        f"<<<EVIDENCE>>>\n{evidence}\n<<<END_EVIDENCE>>>\n\n"
        f"CLAIMS:\n{numbered}\n\n"
        'Return JSON: {"supported": [true/false, ...]} with one entry per claim in order.'
    )
    try:
        data = llm.generate_json(prompt, system=FAITHFULNESS_SYSTEM)
        flags = [bool(x) for x in (data.get("supported") or [])][: len(claims)]
    except (ValueError, KeyError, TypeError):
        return 0.0
    if not flags:
        return 0.0
    return round(sum(flags) / len(claims), 4)


def report_quality(
    report: str,
    retrieved_ids: Sequence[str],
    subquestions: Sequence[str],
) -> dict:
    """Deterministic quality summary for one report (no LLM)."""
    cited = extract_cited_ids(report)
    citations = resolve_citations(cited, retrieved_ids)
    return {
        "citation_accuracy": citations["citation_accuracy"],
        "dangling_citations": citations["dangling"],
        "subquestion_coverage": subquestion_coverage(subquestions, report),
        "answer_relevance": round(
            sum(answer_relevance(q, report) for q in subquestions) / len(subquestions), 4
        )
        if subquestions
        else 0.0,
    }


if __name__ == "__main__":  # pragma: no cover - manual offline inspection
    demo = {
        "report": "Key [MITRE:T1098#0] created after sign-in. The key was deleted [runbook#2].",
        "retrieved_ids": ["MITRE:T1098#0", "runbook#2", "incident#5"],
        "subquestions": ["Was an access key created?", "How was it remediated?"],
    }
    print(json.dumps(report_quality(demo["report"], demo["retrieved_ids"], demo["subquestions"]), indent=2))
