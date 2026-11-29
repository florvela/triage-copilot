# Governance sheet (NIST AI RMF GOVERN · ISO 42001)

Governance record for the triage copilot, framed against the NIST AI RMF GOVERN function and
ISO/IEC 42001. This is an encuadre for a final project, not a claim of formal certification.

## System identity

- **Purpose:** assist a SOC analyst by investigating a structured SIEM alert and producing a
  grounded, cited report plus a proposed response plan.
- **Autonomy level:** multi-agent (planner, investigator, judge, remediator) that selects tools and
  chains decisions, so it is an *agentic system*, not a chatbot. It is **supervised**: it proposes,
  a human disposes. No destructive action runs without human approval.
- **Blast radius:** response tools can disable credentials, block IPs, revoke sessions, isolate
  hosts. In this project they are mocked (`app/adapters/local/mock_tools.py`), but the governance
  is written as if they were real.

## Risk score

Scale: **Low / Moderate / High / Critical**, by autonomy x impact.

- Autonomy: high (multi-agent, tool-selecting).
- Impact of a wrong action: high (destructive security operations).
- Residual risk after controls: **Moderate** — because every destructive action is gated by a
  deterministic policy allow-list (`investigation/approval.py` `_policy_reject`) and by
  human-in-the-loop approval, and the output is grounding-checked.
- Inherent risk without those controls would be **High/Critical**.

## The five governance questions (from the class)

1. **Who authorizes the agent's access to data and tools?** The deploying SOC owner. Tools are
   registered explicitly in `app/adapters/local/mock_tools.py`; the corpus is a curated local set
   (`app/adapters/local/corpus_loader.py`). The agent gets no capability that is not registered.
2. **Which operations require a human?** Every destructive tool (disable credential, block IP,
   revoke sessions, isolate host). Enforced in `investigation/approval.py`; non-destructive tools
   (ticket, notify) run directly. The operation -> approval matrix is the `destructive` flag on each
   tool.
3. **Which risks are acceptable?** A grounded report with hedged hypotheses is acceptable; an
   ungrounded claim presented as fact is not (blocked by `validation/grounding.py`). An autonomous
   destructive action is never acceptable.
4. **Who deploys / suspends the system?** The SOC owner deploys. Suspension criterion: if the audit
   log (`app/adapters/local/audit.py`) shows repeated injection detections or policy rejections, or
   grounding failures, the operator stops the service (stop the CLI / API process). This is the
   human equivalent of the circuit breaker tracked in T14.
5. **Who is accountable?** The named SOC owner (role, not a person, for this project). Accountability
   rests on the audit trail: plans, evidence selection, guard hits and every action decision are
   logged with an `execution_id`.

## Mapping to modules

| Governance decision | Implemented in |
| --- | --- |
| Input trust boundary | `triage_copilot/validation/input_validation.py` |
| Untrusted-content screening | `triage_copilot/validation/injection_guard.py` |
| Output integrity | `triage_copilot/validation/grounding.py` |
| Least-privilege tool policy | `triage_copilot/investigation/approval.py` |
| Human-in-the-loop | `triage_copilot/investigation/approval.py`, `app/adapters/local/approval.py` |
| Accountability / audit | `app/adapters/local/audit.py` |

Related: MAP/MEASURE/MANAGE instrumentation (T04), agent autonomy and per-agent capability
(`docs/AGENT_AUTONOMY.md`, T05), ethics and regulatory framing (`docs/ETHICS_COMPLIANCE.md`, T22).
