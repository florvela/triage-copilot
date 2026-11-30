"""Contract-Net assignment of subquestions to specialist agents/tools (opt-in).

The current flow is single-manager: one investigator answers every subquestion. This module
prototypes the Contract-Net Protocol as an evolution of that design -- a manager announces each
subquestion, every registered contractor (a specialist investigator or tool, described by an
affinity/cost profile) submits a bid, and the manager awards the subquestion to the best
bidder. A bid aggregates capability signals (MITRE-technique affinity, keyword affinity) into a
score using the same weighted aggregation the judge's voting layer uses (T14), minus a cost
penalty, so a cheaper contractor wins a tie.

It is additive, heuristic and advisory: ``orchestration.contract_net`` is off by default, and
even when on the awards are recorded for the audit/trace while retrieval still runs through the
single investigator -- the single-agent flow is never broken. The roster is the extension hook
for routing each subquestion to a genuinely separate agent/tool later.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from triage_copilot.investigation.judge_vote import weighted_score

# How a bid weighs its capability signals. ``keyword`` (per-subquestion) drives the routing so
# each subquestion goes to its own specialist; ``technique`` rewards a MITRE id named in the
# subquestion; ``alert`` is only a mild bias from the alert's techniques so it cannot swamp the
# per-subquestion fit; ``base`` keeps the generalist in contention when nobody else matches.
BID_WEIGHTS: dict[str, float] = {"keyword": 0.45, "technique": 0.30, "alert": 0.10, "base": 0.15}
# Relative weight of the cost penalty subtracted from affinity to form the net bid.
COST_WEIGHT = 0.2


@dataclass(frozen=True)
class Contractor:
    name: str
    techniques: frozenset[str] = frozenset()  # MITRE ids/prefixes this contractor specializes in
    keywords: frozenset[str] = frozenset()
    fuentes: tuple[str, ...] = ()  # source types it prefers (retrieval hint for a real split)
    cost: float = 0.5  # estimated relative cost, lower is cheaper
    base: float = 0.0  # baseline affinity (the generalist's floor)


@dataclass
class Bid:
    contractor: str
    net: float
    affinity: float
    signals: dict[str, float] = field(default_factory=dict)


@dataclass
class Award:
    index: int
    subquestion: str
    winner: str
    fuentes: tuple[str, ...]
    net: float
    bids: list[Bid] = field(default_factory=list)

    def as_record(self) -> dict:
        return {
            "index": self.index,
            "winner": self.winner,
            "net": round(self.net, 3),
            "fuentes": list(self.fuentes),
            "bids": {b.contractor: round(b.net, 3) for b in self.bids},
        }


def default_contractors() -> list[Contractor]:
    """A sensible default roster of specialists plus a cheap generalist fallback."""
    return [
        Contractor(
            name="credential_investigator",
            techniques=frozenset({"T1078", "T1110", "T1555", "T1003", "T1098"}),
            keywords=frozenset({"credential", "password", "login", "account", "auth", "brute", "token", "mfa"}),
            cost=0.5,
        ),
        Contractor(
            name="network_investigator",
            techniques=frozenset({"T1046", "T1071", "T1190", "T1021", "T1041", "T1048"}),
            keywords=frozenset({"network", "lateral", "connection", "port", "exfil", "c2", "beacon", "traffic"}),
            cost=0.5,
        ),
        Contractor(
            name="endpoint_investigator",
            techniques=frozenset({"T1059", "T1055", "T1543", "T1053", "T1047", "T1569"}),
            keywords=frozenset({"process", "execution", "powershell", "binary", "host", "endpoint", "script", "service"}),
            cost=0.5,
        ),
        Contractor(
            name="remediation_specialist",
            keywords=frozenset({"remediate", "contain", "respond", "mitigation", "block", "isolate", "recover", "response"}),
            fuentes=("playbook", "runbook"),
            cost=0.5,
        ),
        Contractor(name="generalist", cost=0.2, base=0.5),
    ]


def _normalize_ids(values: Sequence[str]) -> set[str]:
    return {str(v).strip().upper() for v in values if str(v).strip()}


def _technique_signal(contractor: Contractor, ids: set[str]) -> float:
    """Affinity from MITRE technique fit: fraction of ``ids`` matching the contractor's set."""
    if not contractor.techniques or not ids:
        return 0.0
    hits = sum(1 for tid in ids if any(tid.startswith(spec) for spec in contractor.techniques))
    return min(1.0, hits / len(ids))


def _keyword_signal(contractor: Contractor, words: set[str]) -> float:
    if not contractor.keywords or not words:
        return 0.0
    return min(1.0, len(words & contractor.keywords) / len(contractor.keywords))


def score_bid(
    contractor: Contractor,
    subquestion: str,
    alert_ids: set[str],
    weights: Mapping[str, float] = BID_WEIGHTS,
) -> Bid:
    words = set(re.findall(r"[a-z0-9]+", subquestion.lower()))
    text_ids = _normalize_ids(re.findall(r"[Tt]\d{4}(?:\.\d{3})?", subquestion))
    signals = {
        "keyword": _keyword_signal(contractor, words),
        "technique": _technique_signal(contractor, text_ids),
        "alert": _technique_signal(contractor, alert_ids),
        "base": contractor.base,
    }
    affinity = weighted_score(signals, weights)
    net = affinity - COST_WEIGHT * contractor.cost
    return Bid(contractor=contractor.name, net=net, affinity=affinity, signals=signals)


def assign_subquestions(
    subquestions: Sequence[str],
    alert: dict,
    contractors: Sequence[Contractor] | None = None,
    weights: Mapping[str, float] = BID_WEIGHTS,
) -> list[Award]:
    """Award each subquestion to its best bidder (ties broken by lower cost, then roster order)."""
    roster = list(contractors) if contractors is not None else default_contractors()
    cost_by_name = {c.name: c.cost for c in roster}
    fuentes_by_name = {c.name: c.fuentes for c in roster}
    alert_ids = _normalize_ids(alert.get("mitre_techniques", []))
    awards: list[Award] = []
    for index, subquestion in enumerate(subquestions):
        bids = [score_bid(c, subquestion, alert_ids, weights) for c in roster]
        # Best net bid; tie -> cheaper contractor; still tied -> earliest in the roster.
        winner = max(bids, key=lambda b: (b.net, -cost_by_name[b.contractor]))
        awards.append(
            Award(
                index=index,
                subquestion=subquestion,
                winner=winner.contractor,
                fuentes=fuentes_by_name[winner.contractor],
                net=winner.net,
                bids=bids,
            )
        )
    return awards
