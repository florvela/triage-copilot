"""Prompts for community summaries (T05) and global map-reduce answering (T06)."""

from __future__ import annotations

COMMUNITY_SUMMARY_SYSTEM = (
    "You are a SOC analyst writing a short report-style summary of a cluster of related "
    "security entities (MITRE techniques, tactics, playbooks, runbooks, incidents). Describe "
    "what ties the cluster together and what it means for triage. Use ONLY the provided "
    "entities and relations. Be concise and factual."
)


def community_summary_prompt(entities: list[str], relations: list[str]) -> str:
    ent_block = "\n".join(f"- {e}" for e in entities) or "- (none)"
    rel_block = "\n".join(f"- {r}" for r in relations) or "- (none)"
    return (
        f"Entities:\n{ent_block}\n\nRelations:\n{rel_block}\n\n"
        "Write a 2-4 sentence report-style summary of this community."
    )


MAP_SYSTEM = (
    "You answer a SOC question using ONLY one community summary. If the summary is useful, "
    "give a short partial answer and rate its usefulness 0-100. If irrelevant, rate 0. "
    'Return STRICT JSON: {"answer": "...", "score": 0-100}.'
)


def map_prompt(query: str, summary: str) -> str:
    return f"Question: {query}\n\nCommunity summary:\n{summary}\n\nReturn the JSON."


REDUCE_SYSTEM = (
    "You are a SOC analyst. Synthesize a single grounded answer to the question from the "
    "ranked partial answers (most useful first). Use ONLY those partials. Be concise."
)


def reduce_prompt(query: str, partials: list[str]) -> str:
    joined = "\n\n".join(f"[{i + 1}] {p}" for i, p in enumerate(partials))
    return f"Question: {query}\n\nPartial answers (ranked):\n{joined}\n\nWrite the final answer."
