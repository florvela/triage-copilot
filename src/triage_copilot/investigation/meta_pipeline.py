"""Metacognitive cross-verification layer (self-consistency).

Cognition produces the report and the judge's verdict once; metacognition asks whether that
single trajectory can be trusted. This layer samples the judge's classification several times
and cross-checks the samples: a stable majority decision across independent samples is a
self-consistency signal, while disagreement flags ambiguity. It also scans the final report
for internal contradictions (text that both asserts and denies an incident). The signals
(agreement ratio, majority decision, contradictions) are recorded as metacognitive metadata
and surfaced to the analyst; they never silently override the deterministic decision layer.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from triage_copilot.agents.judge import Decision, JudgeVerdict

# Phrases that assert vs deny an incident. A report carrying both is internally contradictory.
_INCIDENT = ("likely incident", "confirmed incident", "this is an incident", "malicious activity confirmed")
_BENIGN = ("likely false positive", "false positive", "benign activity", "no incident", "not malicious")


@dataclass
class ConsistencyReport:
    decision: Decision
    agreement: float
    samples: int
    contradictions: list[str] = field(default_factory=list)

    @property
    def consistent(self) -> bool:
        return self.agreement >= 0.5 and not self.contradictions


def majority_decision(verdicts: list[JudgeVerdict]) -> tuple[Decision, float]:
    """Majority vote across sampled verdicts; returns (decision, agreement ratio in [0, 1])."""
    if not verdicts:
        return Decision.inconclusive, 0.0
    counts = Counter(v.decision for v in verdicts)
    decision, n = counts.most_common(1)[0]
    return decision, n / len(verdicts)


def detect_contradictions(report: str) -> list[str]:
    """Return contradiction notes when the report both asserts and denies an incident."""
    text = report.lower()
    asserts = [p for p in _INCIDENT if p in text]
    denies = [p for p in _BENIGN if p in text]
    if asserts and denies:
        return [f"report both asserts '{asserts[0]}' and '{denies[0]}'"]
    return []


def cross_verify(verdicts: list[JudgeVerdict], report: str) -> ConsistencyReport:
    decision, agreement = majority_decision(verdicts)
    return ConsistencyReport(decision, round(agreement, 3), len(verdicts), detect_contradictions(report))


def metacognition_note(report: ConsistencyReport) -> str:
    """Analyst-facing note appended to a report whose cross-verification was not consistent."""
    lines = [
        "## Metacognition",
        f"- self-consistency: {report.agreement:.0%} agreement across {report.samples} judge "
        f"samples (majority: {report.decision.value}).",
    ]
    lines += [f"- contradiction flagged: {c}" for c in report.contradictions]
    lines.append(
        "- low agreement or a flagged contradiction means this triage warrants a second analyst review."
    )
    return "\n".join(lines)
