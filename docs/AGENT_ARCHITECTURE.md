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

## Supervisor pattern and handoffs

The orchestrator (`investigate_alert`) is an explicit **supervisor**: it, not any LLM, decides which
subagent runs, in what order, and whether a stage is skipped. The subagents are ReAct units (reason
→ act → observe; see `docs/` note on the ReAct trace). This is the "Supervisor + ReAct" combination
of the class, realised deterministically rather than through a planning LLM.

- **Communication mode:** today it is **subagent/indirect** — the supervisor holds the state and
  passes each agent's typed output to the next (plan → evidence → report → verdict → actions). No
  agent talks to another directly. This keeps every transition auditable at one place.
- **Supervisor decisions:**
  - skip retrieval when the planner returns `needs_retrieval = false`;
  - replan (deterministically) when evidence is below `min_rerank_score`, bounded by
    `orchestration.max_iterations`;
  - choose retrieval filters per subquestion (technique / source type);
  - route every proposed action through the policy gate + human approval before execution.

### Handoff analysis (one candidate)

A **handoff** (direct agent-to-agent communication) could cut an LLM call. The clearest candidate is
**report → judge**: today the report is drafted in one call and the grounding check is a second,
separate call. Folding the grounding verdict into the report step as a single structured output
(`{"report": ..., "grounded": ..., "unsupported": [...]}`) would remove one LLM call per run
(≈ 5 → ≈ 4).

- **Benefit:** −1 LLM call (~20% fewer calls), lower end-to-end latency.
- **Cost / why not done yet:** the judge is deliberately an *independent* reviewer of the report;
  merging the two lets the same generation both write and grade itself, weakening the grounding
  guarantee. For a security copilot the independent check is worth the extra call, so the handoff is
  documented as an option, not applied. The per-run call counter (`docs/COST_LATENCY.md`) is the
  instrument to revisit this trade-off with real numbers.

## Why multi-agent, and the single-agent fallback

The class position is "most problems are solved by a single well-tuned retrieval agent; multi-agent
is justified when there are well-defined, relatively isolated domains" — so the burden is to justify
the split, not assume it.

**Justification here (isolated domains):** the four roles own genuinely separate domains with
different inputs, outputs and *risk profiles* — query decomposition (planner), evidence retrieval
(investigator), independent grounding judgement (judge) and response planning (remediator). The
decisive reason is **privilege isolation**: the acting agent (remediator, the only one holding the
tool registry) is kept structurally apart from the retrieving agent, and the grader (judge) is kept
independent of the writer. A single agent that both retrieves and acts cannot express that
separation, which is the core safety property of a security copilot.

**Control axis (Router → Fully Autonomous):** each role sits deliberately low on the axis.

| Agent | Position on the axis | Autonomy granted |
| --- | --- | --- |
| Planner | Router-like | picks queries; the orchestrator fixes the flow |
| Investigator | Agentic RAG | chooses filters and iterates, but no actions |
| Judge | Router-like | one bounded verdict, no actions |
| Remediator | lowest (least autonomy) | proposes only; policy gate + HITL dispose |

No role is fully autonomous: the orchestrator (not an LLM) fixes stage order, and destructive
actions always pass policy-as-code plus human approval. The least-autonomous agent is, by design,
the only one that can touch destructive capabilities.

**Single-agent (degraded) mode:** the simple path already exists — when the planner returns
`needs_retrieval = false`, the investigator/judge stages are skipped and the run collapses to a
near single-agent flow (plan → report → remediate). The criterion for staying single-agent: the
alert needs **no external evidence** (self-contained, low severity, no corpus lookup) **and no
destructive response**. As soon as retrieval is needed (grounding requirement) or a destructive
action is on the table (privilege-isolation requirement), the multi-agent split earns its cost and
is used. This keeps simple cases cheap without giving up the safety properties on the cases that
need them.

