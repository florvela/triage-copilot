"""Responsive control: a circuit breaker for the investigation pipeline.

When a guardrail/anomaly rule fires critically mid-run (e.g. repeated prompt-injection
detections), the responsive defence is to alert, block the pending response actions and
pause the session rather than let the agents keep acting on poisoned context. Any
destructive action that already applied is rolled back through the saga compensation path.

Everything here is SIMULATED: the rollback runs the mock recovery tools and the alert/pause
are recorded in the audit trail. No real session is suspended and no real infrastructure is
touched. The breaker is opt-in (``orchestration.incident_response``) with a conservative
default of OFF, so the normal flow is unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from triage_copilot.investigation.approval import ActionOutcome
from triage_copilot.investigation.monitoring import is_anomalous_injection_rate
from triage_copilot.investigation.ports import AuditSink
from triage_copilot.investigation.saga import Saga
from triage_copilot.investigation.tools import ToolRegistry


@dataclass
class IncidentResponse:
    triggered: bool = False
    reason: str = ""
    detections: int = 0
    session_paused: bool = False
    rolled_back: list[ActionOutcome] = field(default_factory=list)


def should_trip(detections: int) -> bool:
    """Critical-detection rule: reuse the repeated-injection anomaly threshold."""
    return is_anomalous_injection_rate(detections)


def rollback_actions(
    outcomes: list[ActionOutcome],
    registry: ToolRegistry,
    audit: AuditSink,
    execution_id: str,
) -> list[ActionOutcome]:
    """Roll back already-executed destructive actions in reverse order (simulated)."""
    saga = Saga()
    for outcome in outcomes:
        if outcome.status == "executed" and outcome.destructive:
            saga.record(outcome.tool, outcome.args)
    if not saga.applied:
        return []
    return saga.compensate(registry, audit, execution_id)


def respond(
    detections: int,
    registry: ToolRegistry,
    audit: AuditSink,
    execution_id: str,
    applied: list[ActionOutcome] | None = None,
) -> IncidentResponse:
    """Alert, block/pause the session and roll back applied destructive actions (simulated)."""
    audit.log(execution_id, "incident_alert", rule="repeated_injection", detections=detections)
    rolled_back = (
        rollback_actions(applied, registry, audit, execution_id) if applied else []
    )
    audit.log(execution_id, "session_paused", detections=detections, rolled_back=len(rolled_back))
    return IncidentResponse(
        triggered=True,
        reason="repeated prompt-injection detections in one run",
        detections=detections,
        session_paused=True,
        rolled_back=rolled_back,
    )
