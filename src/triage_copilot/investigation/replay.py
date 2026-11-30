"""Deterministic replay of an investigation from its recorded audit events (event sourcing).

The audit sink already records the flow as an ordered event stream (``plan_created``,
``evidence_selected``, ``classified``, ``grounding_failed``, action events, ``halted``,
``completed``, ...). Reconstructing the run is therefore a pure left-fold over those events,
which makes a failure reproducible from the log alone — no live LLM, no re-retrieval.

This module is pure domain: it folds a list of event dicts into a :class:`ReplayedInvestigation`.
Reading the events from the JSONL log is the adapter's job
(``app/adapters/local/audit_report.read_events``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Events treated as guardrail firings in the reconstructed view.
_GUARDRAIL = {"injection_suspected", "grounding_failed", "anomaly_detected", "output_moderated"}
# Events that describe a response action and its outcome.
_ACTION = {
    "action_pending_approval",
    "action_executed",
    "action_declined",
    "action_rejected",
    "action_blocked_by_policy",
    "action_compensated",
}


@dataclass
class ReplayedInvestigation:
    execution_id: str
    events: list[dict] = field(default_factory=list)
    plan: dict[str, Any] | None = None
    evidence: dict[str, Any] | None = None
    classification: dict[str, Any] | None = None
    grounding: dict[str, Any] | None = None
    actions: list[dict[str, Any]] = field(default_factory=list)
    guardrails: list[dict[str, Any]] = field(default_factory=list)
    halts: list[dict[str, Any]] = field(default_factory=list)
    completed: dict[str, Any] | None = None
    timeline: list[tuple[str, str]] = field(default_factory=list)


def _summary(event: str, record: dict) -> str:
    if event == "plan_created":
        return f"plan: {record.get('subquestions')} subquestions, tecnicas={record.get('tecnicas')}"
    if event == "evidence_selected":
        return f"evidence: {len(record.get('doc_ids') or [])} docs"
    if event == "classified":
        return f"classified: {record.get('decision')} (conf={record.get('confidence')})"
    if event in _ACTION:
        return f"{event}: {record.get('tool')} {record.get('args', {})}"
    if event == "halted":
        return f"halted: {record.get('reason')} @ iter {record.get('iterations')}"
    if event == "completed":
        return f"completed: grounded={record.get('grounded')}, actions={record.get('actions')}"
    return event


def replay(execution_id: str, events: list[dict]) -> ReplayedInvestigation:
    """Fold the events of one execution into a reconstructed investigation state."""
    run = ReplayedInvestigation(execution_id=execution_id)
    for record in events:
        if record.get("execution_id") != execution_id:
            continue
        event = record.get("event", "")
        run.events.append(record)
        run.timeline.append((record.get("ts", ""), _summary(event, record)))
        if event == "plan_created":
            run.plan = {k: record.get(k) for k in ("needs_retrieval", "subquestions", "tecnicas")}
        elif event == "evidence_selected":
            run.evidence = {k: record.get(k) for k in ("doc_ids", "chunk_ids", "remediation")}
        elif event == "classified":
            run.classification = {
                k: record.get(k) for k in ("decision", "confidence", "missing_evidence", "citations")
            }
        elif event == "grounding_failed":
            run.grounding = {"grounded": False, "reason": record.get("reason"), "confidence": record.get("confidence")}
        elif event in _ACTION:
            run.actions.append({k: record.get(k) for k in ("event", "tool", "args", "reason", "destructive") if k in record} | {"event": event})
        elif event in _GUARDRAIL:
            run.guardrails.append(record)
        elif event == "halted":
            run.halts.append({"reason": record.get("reason"), "iterations": record.get("iterations")})
        elif event == "completed":
            run.completed = {k: record.get(k) for k in ("grounded", "used_retrieval", "citations", "actions", "llm_calls")}
    if run.completed is not None and run.grounding is None:
        run.grounding = {"grounded": run.completed.get("grounded")}
    return run


def replay_all(events: list[dict]) -> dict[str, ReplayedInvestigation]:
    """Reconstruct every execution present in the event stream, keyed by execution_id."""
    ids: list[str] = []
    seen: set[str] = set()
    for record in events:
        exec_id = record.get("execution_id")
        if exec_id and exec_id not in seen:
            seen.add(exec_id)
            ids.append(exec_id)
    return {exec_id: replay(exec_id, events) for exec_id in ids}
