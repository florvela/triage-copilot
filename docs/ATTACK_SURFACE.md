# Attack surface analysis (OWASP LLM)

Design-level analysis of the attack surface, referencing the OWASP Top 10 for LLM Applications
(2025). Not every control is implemented; the ones that are point to the module that enforces them.

| Surface | OWASP risk | Control | Implemented |
| --- | --- | --- | --- |
| API input (alert) | LLM01 Prompt Injection via event fields (`user_agent`, names); malformed/oversized input | Pydantic schema validation with length and range limits; the alert is treated as data | yes — `src/triage_copilot/validation/input_validation.py` |
| Retrieved chunks | LLM01 indirect prompt injection; LLM04 data/model poisoning of the corpus | Heuristic injection screening of retrieved chunks before they reach the LLM | yes — `src/triage_copilot/validation/injection_guard.py`, applied in `src/triage_copilot/agents/investigator.py` |
| Untrusted event | LLM01 injection embedded in `matched_event` | The event is screened and flagged in the audit log (with the triggering span); treated as data, not instructions | yes — `src/triage_copilot/investigation/orchestrator.py` (logs `injection_suspected`) |
| Agent-to-agent communication | Propagation of untrusted content between agents; LLM05 improper output handling | Retrieved content passes the injection screen before crossing to generation; typed messages between agents | partial — screening + typed contracts |
| Tool use | LLM06 excessive agency | Destructive actions are gated by human approval and a deterministic policy gate (tool + parameter allow-list) before any tool runs | yes — `src/triage_copilot/investigation/approval.py` (HITL + `_policy_reject`) |
| Report output | LLM02 sensitive info disclosure; LLM09 misinformation / hallucination | Grounding guard (judge) rejects ungrounded claims before returning the report | yes — `src/triage_copilot/validation/grounding.py`, `src/triage_copilot/agents/judge.py` |
| Secrets / config | credential exposure | API keys and environment values via `.env`, never hardcoded | yes — `src/app/config.py`, `.env.example` |
| Observability | lack of traceability on incident | Audit log in JSONL (event, source, decision), without dumping documents or credentials | yes — `src/app/adapters/local/audit.py` |

## Implemented controls (summary)

1. Input validation (schema + limits).
2. Indirect injection screening of retrieved chunks and the matched event.
3. Grounding guard on the output.
4. Human-in-the-loop approval plus a deterministic policy gate (tool + parameter allow-list) on
   destructive response actions.
5. Secrets via environment.
6. Audit logging.

## Not implemented (documented surface)

- Full agent-to-agent output sanitisation beyond injection screening.
- Redaction/pseudonymisation of entity names before sending to the LLM.
- A calibrated injection classifier (the current detector is heuristic; Meta Prompt Guard 2 is the
  intended drop-in, see notes).

These are identified as part of the surface but left out of scope, consistent with "implement some,
not all" from the course guidance.
