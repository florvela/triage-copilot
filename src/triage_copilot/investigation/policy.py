"""Policy-as-code gate for response actions.

The decision of whether an action may run autonomously, needs human approval, or must be
blocked is expressed as declarative data (a severity -> confidence table), not scattered
if/else. The engine (`decide`) applies it against the run context (alert severity, whether
the action is destructive, the judge's confidence). Destructive actions never auto-run; a
destructive action proposed under low confidence for its severity is blocked outright.

Thresholds are adaptive: a lower-severity alert demands higher confidence before a
destructive action is even allowed to reach human approval.
"""

from __future__ import annotations

from typing import Literal

Decision = Literal["auto", "human", "block"]

# severity -> minimum judge confidence to allow a destructive action to reach approval.
DESTRUCTIVE_MIN_CONFIDENCE: dict[str, float] = {
    "critical": 0.3,
    "high": 0.4,
    "medium": 0.6,
    "low": 0.8,
}
DEFAULT_MIN_CONFIDENCE = 0.6


def decide(severity: str, destructive: bool, confidence: float) -> Decision:
    if not destructive:
        return "auto"
    threshold = DESTRUCTIVE_MIN_CONFIDENCE.get((severity or "").lower(), DEFAULT_MIN_CONFIDENCE)
    if confidence < threshold:
        return "block"
    return "human"
