# Cognitive agent loop (perception → cognition → action → monitoring)

Cognitive AI emulates the human loop: **perception** (fuse inputs) → **cognition** (memory +
knowledge base + decision) → **action** (execute) → **monitoring** (observe the resulting state),
all as context management inside a feedback loop. This maps each phase to the concrete module in the
copilot so the pipeline can be read — and audited — as that loop.

## Phase → module

| Phase | What it does here | Where it lives |
| --- | --- | --- |
| Perception | Ingest + normalise the SIEM alert; screen `matched_event` for injection before it reaches any model | `validation/input_validation.py`, `validation/injection_guard.py` (`score_event`) |
| Cognition | Decompose the alert (planner), retrieve + screen evidence (investigator over hybrid RAG), draft the report, judge grounding | `agents/planner.py`, `agents/investigator.py` + `rag/*`, `orchestrator._write_report`, `agents/judge.py` |
| Action | Propose response tools, gate by policy-as-code, run through HITL approval, execute the approved tools | `agents/remediator.py`, `investigation/policy.py`, `investigation/approval.py` |
| Monitoring | Observe the post-action state: capture action outcomes, run anomaly rules over the run, write the closure note, emit the audit trail | `investigation/monitoring.py`, `orchestrator._write_closure`, `app/adapters/local/audit.py` |

## The loop in `investigate_alert`

```
alert ──► Perception ──► Cognition ──► Action ──► Monitoring ──► grounded report + outcomes
              │              │            │            │
         input guard    plan/retrieve  propose/     anomaly rules,
         + normalise    judge ground   gate/HITL     closure, audit
                             ▲                            │
                             └──── replan on weak ◄───────┘
                                   evidence (feedback)
```

The feedback edge is real, not decorative: when the judge/evidence signal is weak the orchestrator
**replans** with a broader query (`planner.replan`) and re-enters cognition, and the budget/halting
guards (`investigation/budget.py`, `investigation/halting.py`) decide when the loop stops. The
monitoring phase is explicit — the run does not end at the action: `is_anomalous_injection_rate`
flags repeated-injection evasion within one run, the closure note records what was actually done
(including actions left pending or declined at the HITL gate), and every phase emits structured
audit events under one `execution_id`.

## Why name the phases

The planner→investigator→judge→remediator chain already had this shape; naming the phases makes the
architecture auditable (each phase has a clear owner and a clear hand-off), clarifies where a new
capability belongs (e.g. a knowledge graph is a *cognition*-phase knowledge base; a new MCP tool is
an *action*-phase capability), and ties the monitoring phase — easy to omit when an agent "ends at
the action" — back into the loop.

## References

Clase 6, PDF page 5 (cognitive AI feedback loop). Related: `docs/AGENT_ARCHITECTURE.md` (flow and
control axis), `docs/CONTEXT_ENGINEERING.md` (context layers per phase).
