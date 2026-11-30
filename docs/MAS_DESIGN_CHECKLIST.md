# MAS implementation checklist (seven steps, applied)

The class gives a seven-step checklist for building a multi-agent system: define the problem and
objectives, design the agents, model the environment, choose communication methods, choose
coordination strategies, test and validate, deploy and monitor. This walks each step over
secops-rag-copilot as a completeness check and lists the gaps it exposes.

## 1. Problem and objectives

Triage a structured SIEM alert into a **grounded, cited report** plus a **gated response plan**, all
local and free. Success = every factual claim is supported by cited evidence, no destructive action
runs without human approval, and the run is auditable end to end.

## 2. Agents (role, capabilities, independence)

| Agent | Role | Perceives | Actions | Decides by | Independence |
| --- | --- | --- | --- | --- | --- |
| Planner | decompose alert | alert fields (severity, techniques, event) | none | LLM over alert | low (Router-like) |
| Investigator | retrieve evidence | alert + corpus (guard-screened) | hybrid RAG search only | filters + iteration over rerank scores | medium (no actions) |
| Judge | grounding verdict | report + evidence | none | LLM, independent of the writer | low (one bounded verdict) |
| Remediator | plan response | alert + report | response tool registry | function-calling proposal | lowest (proposes only; gated) |

Privilege isolation is the key property: only the remediator holds the `ToolRegistry`; the judge is
independent of the report writer (see `docs/AGENT_AUTONOMY.md`).

## 3. Environment

The world the agents act in: the **corpus** (MITRE ATT&CK + playbooks + runbooks + incidents,
`app/adapters/local/corpus_loader.py`), the **hybrid retriever** (`rag/*`), the **MCP tool surface**
(`investigation/tools.py` + `app/adapters/local/mock_tools.py` + `mcp_server.py`, role-filtered by
`tool_access.py`), the per-user **long-term memory** (`app/adapters/local/memory_store.py`), and the
**audit sink** (`app/adapters/local/audit.py`). A knowledge-graph layer over the corpus is a
*planned* environment component (Clase 6 T01–T07), not built.

## 4. Communication methods

Today: **supervisor/indirect** — the orchestrator holds state and passes each agent's typed output
(dataclass) to the next; no agent talks to another directly, which keeps every transition auditable
in one place (`investigation/orchestrator.py`). Hand-offs are also recorded as `ReActStep` entries
(`investigation/models.py`). Gap: a typed inter-agent message contract with FIPA-ACL-style
performatives (Clase 6 T13) is not yet applied; payloads are dataclasses + hand-written JSON.

## 5. Coordination strategies

Deterministic supervisor decisions: skip retrieval (`needs_retrieval`), replan on weak evidence
bounded by `max_iterations`, halt on marginal-gain convergence (`halting.py`) or budget
(`budget.py`), and route every proposed action through **policy-as-code** (`policy.py`) plus
**human approval** (`approval.py`). Gap: a vote/score aggregation in the judge (contract-net style,
Clase 6 T14) is designed but not applied — the grounding verdict is a single LLM judgement today.

## 6. Testing and validation

Golden retrieval eval (`app/eval/run.py`, P@k / R@k / nDCG / MRR), injection-detection eval
(`app/eval/injection_eval.py`), and 138 unit tests across agents, RAG, guards, policy, approval,
budget, halting, memory and tracing. Grounding is enforced at run time by the judge.

## 7. Deployment and monitoring

Local-first deployment (ADR 0001); CLI + FastAPI entry points. Monitoring: one `execution_id` per
run, structured JSONL audit of every phase, per-run LLM call/latency metering
(`llm/metering.py`), and an anomaly rule for repeated injection within a run (`monitoring.py`). Gap:
per-step latency and export to an external observability backend (Clase 6 T17) are run-level today,
not per-step.

## Gaps surfaced (follow-up tasks)

- Knowledge-graph environment layer and graph retriever — T01–T07 (new subsystem, deferred).
- Typed inter-agent message contract (FIPA-ACL-style) — T13.
- Vote/score aggregation in the judge (contract-net) — T14.
- Per-step latency + external observability export — T17.
- Graph-backed evolving memory of past investigations — T10.
