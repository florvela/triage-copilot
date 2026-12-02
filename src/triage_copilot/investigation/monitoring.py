"""Detective control: simple behavioural-anomaly rules over a single run.

Trace id (``execution_id``) and per-step audit events are produced by the orchestrator and
the audit sink. This module adds a lightweight rule to flag anomalous behaviour — repeated
injection detections within one investigation — so a probing/evasion attempt stands out
beyond a single logged hit.
"""

from __future__ import annotations

# Number of injection detections within one run above which the run is anomalous.
REPEATED_INJECTION_THRESHOLD = 3


def is_anomalous_injection_rate(
    flagged_count: int, threshold: int = REPEATED_INJECTION_THRESHOLD
) -> bool:
    """True when a single run accumulates enough injection detections to look like a
    deliberate, repeated evasion attempt rather than one incidental hit."""
    return flagged_count >= threshold
