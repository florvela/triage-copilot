# Agent autonomy and per-agent capability

## Is it agentic?

Yes. The copilot is a multi-agent system: the planner decomposes the alert into subquestions, the
investigator selects retrieval queries and evaluates evidence, the judge checks grounding, and the
remediator selects response tools (function-calling style). Agents hand off typed results and the
remediator's actions depend on the earlier steps. This is the "agentic system" of the class, which
carries the larger attack surface of the OWASP Top 10 Agentic.

## Capability matrix (least privilege per agent)

Each agent gets only the capabilities its role needs. Tools (the only destructive capability) are
reachable **solely** through the remediator.

| Agent | File | Reads | Tools / actions | Can act destructively? |
| --- | --- | --- | --- | --- |
| Planner | `agents/planner.py` | alert fields | none | no |
| Investigator | `agents/investigator.py` | alert + corpus (screened chunks) | retrieval only (no action tools) | no |
| Judge | `agents/judge.py` | report + evidence | none | no |
| Remediator | `agents/remediator.py` | alert + report | response tool registry | proposes only; execution gated |

Enforcement today is **structural**: only the remediator is constructed with the `ToolRegistry`
(`investigation/orchestrator.py` passes `tools` into `_remediate`, which builds `Remediator(llm, tools)`).
The planner, investigator and judge are never handed a tool registry, so they cannot invoke actions.
No agent has access to all capabilities by default; the retrieving agent (investigator) is separate
from the acting agent (remediator).

The remediator *proposes*; it never executes. Execution passes through the deterministic policy gate
and human approval in `investigation/approval.py` (see T06, T12).

## Hardening not yet wired

- A per-agent tool allow-list declared in `config.py` and enforced at the registry level would turn
  the structural separation above into an explicit, data-driven policy. Left as a follow-up so the
  current in-process wiring is not changed.
