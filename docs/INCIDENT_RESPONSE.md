# Incident response: alert, block/pause and rollback

Responsive control (NIST AI RMF MANAGE; OWASP defensive "detect -> respond"). When a
guardrail or anomaly rule fires critically during an investigation, the pipeline must stop
acting on poisoned context instead of pushing through to a response action.

Implemented in `src/triage_copilot/investigation/incident_response.py` and wired into the
orchestrator behind `orchestration.incident_response` (default **OFF** — the normal flow is
unchanged).

## Trigger

`should_trip(detections)` reuses the repeated-injection anomaly rule
(`monitoring.is_anomalous_injection_rate`, threshold 3). The orchestrator counts detections
across the run (`matched_event` + every flagged retrieved chunk) and evaluates the breaker
after retrieval, **before** any remediation runs.

## Response (all simulated)

When tripped, `respond(...)`:

1. **Alert** — audit event `incident_alert` (rule, detection count).
2. **Block** — remediation is skipped entirely, so no response action is proposed or
   executed after the abort; the report carries an `INCIDENT RESPONSE` note and the ReAct
   trace records a `circuit_breaker` step.
3. **Pause** — audit event `session_paused`; the result carries an `IncidentResponse`.
4. **Rollback** — any destructive action that already applied is compensated in reverse
   order through the saga (`saga.Saga` + the mock recovery tools: `enable_credential`,
   `unblock_ip`, `restore_sessions`, `release_host`). In the linear pipeline nothing
   destructive executes before the breaker, so this is normally a no-op; the path exists for
   flows where an action preceded the detection, and audits each compensation.

No real session is suspended and no real infrastructure is touched. A production adapter
would register real recovery tools under the same names and a real session-suspend hook.

## Rollback of unconfirmed actions

Destructive actions already require human approval (`investigation/approval.py`): without an
approver they are returned as `pending_approval` and never executed. "Rollback" of an
unconfirmed action is therefore simply discarding the pending action (blocked by the breaker
and audited); rollback of a *confirmed, executed* action is the saga compensation above.
