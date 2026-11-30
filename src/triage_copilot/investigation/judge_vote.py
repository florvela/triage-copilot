"""Coordination layer for the judge: aggregate evidence signals into a decision by voting.

The judge proposes one decision plus a rubric of criterion scores. Rather than trust that
single monolithic judgment, this layer treats each rubric criterion as an independent voter
that casts a weighted score (a bid) for the proposed decision, and optionally folds in a panel
of judge samples that each cast a majority vote. The ballots are aggregated by a configurable
rule (weighted score, criterion majority, or both) into a consensus signal. When the voters do
not reach consensus the case is marked inconclusive and the response confidence is capped so a
destructive remediation cannot auto-fire on a split decision.

The layer is additive and opt-in (``judge.voting_enabled``, default off): with voting disabled
the judge's decision is untouched, and when enabled it can only make the decision more
conservative (push toward inconclusive) -- it never flips an abstention into an incident.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from triage_copilot.agents.judge import CRITERIA, Decision, JudgeVerdict
from triage_copilot.investigation.meta_pipeline import majority_decision

# Weight each rubric criterion as a voter. Relevance/coverage carry the most weight (they
# decide whether the evidence even answers the alert); consistency/source are corroborating.
CRITERION_WEIGHTS: dict[str, float] = {
    "relevance": 0.25,
    "coverage": 0.25,
    "grounding": 0.20,
    "consistency": 0.15,
    "source": 0.15,
}


@dataclass
class Ballot:
    voter: str
    score: float
    weight: float
    vote: bool  # score cleared the per-voter threshold


@dataclass
class VoteTally:
    aggregate: float
    votes_for: int
    votes_total: int
    rule: str
    consensus: bool
    ballots: list[Ballot] = field(default_factory=list)
    juror_majority: Decision | None = None
    juror_agreement: float | None = None

    def as_record(self) -> dict:
        """Flat, audit-friendly view of the ballots and the aggregate outcome."""
        record = {
            "aggregate": round(self.aggregate, 3),
            "votes_for": self.votes_for,
            "votes_total": self.votes_total,
            "rule": self.rule,
            "consensus": self.consensus,
            "ballots": {b.voter: round(b.score, 3) for b in self.ballots},
        }
        if self.juror_majority is not None:
            record["juror_majority"] = self.juror_majority.value
            record["juror_agreement"] = round(self.juror_agreement or 0.0, 3)
        return record


@dataclass
class CoordinatedDecision:
    verdict: JudgeVerdict
    tally: VoteTally
    effective_confidence: float


def weighted_score(signals: Mapping[str, float], weights: Mapping[str, float]) -> float:
    """Normalized weighted mean of ``signals`` using ``weights`` (shared with assignment)."""
    total_w = sum(weights.get(k, 0.0) for k in signals)
    if total_w <= 0:
        return 0.0
    return sum(weights.get(k, 0.0) * float(v) for k, v in signals.items()) / total_w


def score_ballots(
    criteria_scores: Mapping[str, float], weights: Mapping[str, float], vote_threshold: float
) -> list[Ballot]:
    """One ballot per rubric criterion: its score is the bid, cleared threshold is its vote."""
    return [
        Ballot(
            voter=name,
            score=float(criteria_scores.get(name, 0.0)),
            weight=weights.get(name, 0.0),
            vote=float(criteria_scores.get(name, 0.0)) >= vote_threshold,
        )
        for name in CRITERIA
    ]


def tally_votes(
    verdict: JudgeVerdict,
    *,
    weights: Mapping[str, float] = CRITERION_WEIGHTS,
    vote_threshold: float = 0.5,
    min_aggregate: float = 0.5,
    rule: str = "weighted",
    jurors: list[JudgeVerdict] | None = None,
) -> VoteTally:
    """Aggregate the criterion ballots (and optional juror panel) into a consensus signal."""
    ballots = score_ballots(verdict.criteria_scores, weights, vote_threshold)
    aggregate = weighted_score({b.voter: b.score for b in ballots}, weights)
    votes_for = sum(1 for b in ballots if b.vote)
    votes_total = len(ballots)

    weighted_ok = aggregate >= min_aggregate
    majority_ok = votes_for * 2 > votes_total
    if rule == "majority":
        criteria_ok = majority_ok
    elif rule == "both":
        criteria_ok = weighted_ok and majority_ok
    else:  # "weighted" (default)
        criteria_ok = weighted_ok

    juror_majority: Decision | None = None
    juror_agreement: float | None = None
    juror_ok = True
    if jurors and len(jurors) > 1:
        juror_majority, juror_agreement = majority_decision(jurors)
        juror_ok = juror_majority is verdict.decision and juror_agreement >= vote_threshold

    return VoteTally(
        aggregate=aggregate,
        votes_for=votes_for,
        votes_total=votes_total,
        rule=rule,
        consensus=criteria_ok and juror_ok,
        ballots=ballots,
        juror_majority=juror_majority,
        juror_agreement=juror_agreement,
    )


def coordinate_decision(
    verdict: JudgeVerdict,
    *,
    weights: Mapping[str, float] = CRITERION_WEIGHTS,
    vote_threshold: float = 0.5,
    min_aggregate: float = 0.5,
    rule: str = "weighted",
    min_confidence: float = 0.5,
    jurors: list[JudgeVerdict] | None = None,
) -> CoordinatedDecision:
    """Coordinate the final decision by vote aggregation; abstain when there is no consensus.

    Returns the (possibly abstained) verdict, the recorded tally, and an effective confidence
    that is capped below ``min_confidence`` on a no-consensus abstention so the policy gate
    blocks any destructive response. Never upgrades an inconclusive verdict.
    """
    tally = tally_votes(
        verdict,
        weights=weights,
        vote_threshold=vote_threshold,
        min_aggregate=min_aggregate,
        rule=rule,
        jurors=jurors,
    )
    if tally.consensus or verdict.decision is Decision.inconclusive:
        return CoordinatedDecision(verdict.model_copy(deep=True), tally, verdict.confidence)

    reason = (
        f"no voting consensus: aggregate {tally.aggregate:.2f} / "
        f"{tally.votes_for}of{tally.votes_total} criteria (rule={tally.rule})"
    )
    missing = list(verdict.missing_evidence)
    if reason not in missing:
        missing.append(reason)
    abstained = verdict.model_copy(
        update={"decision": Decision.inconclusive, "missing_evidence": missing}
    )
    # Cap confidence just below the destructive-action floor so a split decision cannot
    # auto-trigger a destructive remediation.
    effective = min(verdict.confidence, max(0.0, min_confidence - 0.01))
    return CoordinatedDecision(abstained, tally, effective)
