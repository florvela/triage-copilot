# Agent architecture and control/autonomy axis

Where the copilot sits on the agent-architecture axis of the class (Naive RAG → Router / Agentic
RAG → Multi-agent → Fully Autonomous) and why. The pattern chosen drives token cost, latency,
accumulated error and UX.

## Classification: multi-agent with orchestration (not fully autonomous)

The copilot is a **multi-agent system with a deterministic orchestrator**, not a single router and
not a fully autonomous agent:

- It is **not a Naive RAG** pipeline: retrieval is decided and parameterised at run time (technique
  filter, source-type filter, replanning on weak evidence), not a fixed retrieve-then-answer chain.
- It is **not a simple Router / single Agentic RAG**: a router is one agent that picks a source per
  query. Here four specialised agents with distinct prompts, inputs and outputs are chained — the
  acting agent (remediator) is kept structurally separate from the retrieving agent (investigator),
  which a single router cannot express.
- It is **not fully autonomous**: the orchestrator (not the LLM) fixes the order of the stages, and
  every destructive action is gated by a deterministic policy allow-list plus human approval. The
  model proposes; a human disposes.

The orchestration lives in `investigation/orchestrator.py` (`investigate_alert`), which owns the
flow and the control decisions. The agents are the reasoning units; the orchestrator is the
supervisor (see "Supervisor pattern and handoffs" below).

## Flow

```
SIEM alert (JSON)
      │
      ▼
injection guard (score matched_event)        validation/injection_guard.py
      │
      ▼
┌──────────────── orchestrator (supervisor) ────────────────┐  investigation/orchestrator.py
│                                                           │
│  Planner ──► subquestions + remediation queries           │  agents/planner.py
│     │                                                     │
│     ▼                                                     │
│  Investigator ──► hybrid RAG per subquestion              │  agents/investigator.py + rag/*
│     │   (technique / source filters, guard screening)     │
│     ▼                                                     │
│  (report drafted from selected evidence)                  │  orchestrator._write_report
│     │                                                     │
│     ▼                                                     │
│  Judge ──► grounding verdict                              │  agents/judge.py
│     │                                                     │
│     ▼                                                     │
│  Remediator ──► proposed response actions                 │  agents/remediator.py
│     │                                                     │
│     ▼                                                     │
│  approval gate (policy allow-list + HITL) ──► execute     │  investigation/approval.py
└───────────────────────────────────────────────────────────┘
      │
      ▼
grounded report + citations + action outcomes + closure note
```

## Agent → domain → tools

Like the travel example of the class (each agent owns a domain), each agent here owns one SOC
sub-task and gets only the capabilities that domain needs:

| Agent | Domain | Reads | Tools / capabilities | Destructive? |
| --- | --- | --- | --- | --- |
| Planner | Planning / query decomposition | alert fields | none (LLM only) | no |
| Investigator | Evidence retrieval | alert + corpus (guard-screened) | hybrid RAG search (technique / source filters) | no |
| Judge | Output judgement (grounding) | report + evidence | none (LLM only) | no |
| Remediator | Response planning | alert + report | response tool registry (function-calling) | proposes only; execution gated |

Only the remediator is constructed with the `ToolRegistry`, so the retrieving agent and the acting
agent are structurally separate (see `docs/AGENT_AUTONOMY.md`).

## LLM calls per end-to-end run

Each LLM call is the dominant latency and the main source of context-handling error, so the pattern
is chosen to keep the count low. For one alert (tools wired):

| Stage | LLM calls |
| --- | --- |
| Planner (`plan`) | 1 |
| Investigator (retrieval) | 0 (deterministic RAG; no LLM) |
| Report draft | 1 |
| Judge (grounding) | 1 |
| Remediator (propose) | 1 |
| Closure note | 1 |
| **Total** | **≈ 5** |

Notes:
- `replan()` is deterministic (no LLM), so extra retrieval iterations do not add calls.
- When the planner decides `needs_retrieval = false`, the investigator/judge pass is skipped
  (≈ 4 calls: planner + report + remediator + closure).
- Malformed JSON triggers one retry in planner/judge/remediator, adding at most one call each.

### Opportunities to reduce calls

- **Handoff investigator → judge:** fold the grounding check into the report step as a single
  structured call, saving one LLM call (analysed in "Supervisor pattern and handoffs").
- **Merge closure into the report** for low-severity alerts where no action is proposed.
- **Per-role models** (`settings.llm.models`) already let the cheap stages (planner, judge) run on a
  small model and reserve a larger model for the report only.

Call count, latency and totals are instrumented per run (see `docs/COST_LATENCY.md`).
