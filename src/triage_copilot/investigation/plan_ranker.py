"""Multiple candidate plans + external ranking (Tree-of-Thoughts style).

Rather than commit to a single plan, the planner can propose several candidates and an
external evaluator scores each and keeps the best, so the run does not hinge on one sampling
trajectory. The evaluator is a set of cheap, explicit heuristics — MITRE coverage of the
alert, subquestion breadth, whether remediation is covered, and how specific the subquestions
are to the technique/event — not another LLM call, so ranking is deterministic and free. The
weights and per-criterion scores are returned alongside the winner for the audit trail.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from triage_copilot.agents.planner import Plan

WEIGHTS = {"mitre": 0.35, "breadth": 0.20, "remediation": 0.20, "specificity": 0.25}


@dataclass
class ScoredPlan:
    plan: Plan
    score: float
    scores: dict[str, float]


def _mitre_coverage(plan: Plan, alert: dict) -> float:
    wanted = {t.lower() for t in alert.get("mitre_techniques", [])}
    if not wanted:
        return 1.0 if plan.tecnicas else 0.5
    have = {t.lower() for t in plan.tecnicas}
    return len(wanted & have) / len(wanted)


def _breadth(plan: Plan) -> float:
    # Reward 2-3 distinct subquestions; a single question under-covers, more adds little.
    distinct = len({q.strip().lower() for q in plan.subquestions})
    return min(1.0, distinct / 3) if distinct else 0.0


def _remediation(plan: Plan) -> float:
    return 1.0 if plan.remediation else 0.0


def _specificity(plan: Plan, alert: dict) -> float:
    # Fraction of subquestions that name a MITRE id or a content word from the description.
    ids = {t.lower() for t in alert.get("mitre_techniques", [])}
    keywords = {w for w in re.findall(r"[a-z]{4,}", alert.get("description", "").lower())}
    if not plan.subquestions:
        return 0.0
    hits = sum(
        1
        for q in plan.subquestions
        if any(i in q.lower() for i in ids) or any(k in q.lower() for k in keywords)
    )
    return hits / len(plan.subquestions)


def score_plan(plan: Plan, alert: dict) -> dict[str, float]:
    return {
        "mitre": _mitre_coverage(plan, alert),
        "breadth": _breadth(plan),
        "remediation": _remediation(plan),
        "specificity": _specificity(plan, alert),
    }


def rank_plans(plans: list[Plan], alert: dict) -> list[ScoredPlan]:
    """Score every candidate and return them best-first (ties keep input order, stable)."""
    scored = [
        ScoredPlan(plan, round(sum(WEIGHTS[k] * v for k, v in s.items()), 3), s)
        for plan in plans
        for s in [score_plan(plan, alert)]
    ]
    return sorted(scored, key=lambda sp: sp.score, reverse=True)


def best_plan(plans: list[Plan], alert: dict) -> Plan:
    return rank_plans(plans, alert)[0].plan
