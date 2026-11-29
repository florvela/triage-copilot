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

## CIA triad threat model (per component)

Each pipeline stage is mapped to a classic attack (passive: eavesdropping, traffic analysis;
active: masquerade, replay, message modification, denial of service) and to the CIA vertex it
threatens (Confidentiality / Integrity / Availability). The last column names the control in place
or marks a gap.

| Component | File (`src/...`) | Threat (passive/active) | CIA | Control / gap |
| --- | --- | --- | --- | --- |
| Alert ingestion | `triage_copilot/validation/input_validation.py` | active: message modification, masquerade (forged alert); passive: eavesdropping on PII in the event | I, C | schema + size limits; PII redaction is a **gap** (T19) |
| Alert normalization | `triage_copilot/validation/input_validation.py` (`normalize_alert`) | active: modification of nested fields | I | typed coercion + MITRE enrichment from a trusted map |
| Hybrid RAG retrieval | `triage_copilot/rag/hybrid.py`, `rag/indexing.py` | active: corpus/message modification (indirect injection, poisoning) | I | injection screening of chunks; provenance via citations |
| Corpus / index store | `app/adapters/local/corpus_loader.py`, `rag/bm25_index.py` | active: data poisoning; passive: traffic analysis of queries | I, C | curated local corpus; index persisted on disk; signing is a **gap** |
| Planner | `triage_copilot/agents/planner.py` | active: masquerade (goal hijack via injected plan) | I | runs on alert fields only; output consumed as data |
| Investigator | `triage_copilot/agents/investigator.py` | active: indirect injection from retrieved chunks | I, C | injection guard screens chunks before generation |
| Judge | `triage_copilot/agents/judge.py` | active: modification (ungrounded claims) | I | grounding guard rejects unsupported claims |
| Remediator | `triage_copilot/agents/remediator.py` | active: masquerade, excessive agency (unauthorized action) | I, A | tools-only actions, args filtered to the tool schema |
| Tool execution / MCP | `app/adapters/local/mcp_server.py`, `mock_tools.py`, `investigation/tools.py` | active: masquerade (tool poisoning), DoS (runaway actions) | I, A | deterministic policy gate + allow-list; description scan (T16) |
| Human approval | `triage_copilot/investigation/approval.py`, `app/adapters/local/approval.py` | active: replay / unauthorized destructive action | I, A | HITL gate on destructive tools; every decision audited |
| Audit sink | `app/adapters/local/audit.py` | passive: eavesdropping; active: log tampering | C, I | uniform JSONL events (no document/credential dumps); immutability is a **gap** |
| API entrypoint | `app/api/main.py` | active: DoS (unbounded consumption) | A | input validation; rate limiting is a **gap** (T17) |

Passive threats (eavesdropping, traffic analysis) mainly touch Confidentiality of the alert, the
corpus and the audit log; active threats (masquerade, replay, modification, DoS) touch Integrity of
the report and Availability of the pipeline. Every module under `src/triage_copilot/` and
`src/app/adapters/local/` appears at least once above.

## Controls by defense type

The four defense types from the class, each mapped to the controls in this repo. The gates on the
request -> response path are listed so the "several gates" of the flow are explicit.

**Preventive** (static barriers, gates, permissions — block before anything happens):
- `validation/input_validation.py` — schema + size limits on the alert (gate 1).
- `validation/injection_guard.py` — screens `matched_event` and retrieved chunks (gate 2).
- `validation/grounding.py` — rejects ungrounded report claims (gate 3).
- `investigation/approval.py` `_policy_reject` — tool + parameter allow-list, outside the LLM (gate 4).
- `investigation/approval.py` HITL — destructive actions blocked until approved (gate 5).

**Proactive** (adversarial testing before the incident):
- `app/eval/injection_eval.py` — labelled adversarial/benign battery, detection + false-positive rate.
- `app/eval/run.py` + `goldens.json` — retrieval quality on a verified golden set.

**Detective** (record, monitor, alert):
- `app/adapters/local/audit.py` — JSONL audit of plans, evidence, guard hits and actions.
- `app/logging_setup.py` — per-step execution trace correlated by `execution_id`.
- `investigation/monitoring.py` — repeated-injection anomaly rule over a run's guard hits.

**Responsive** (correct, block, pause, revert after detection):
- `investigation/approval.py` — pending/declined destructive actions are never executed (nothing to roll back).
- Circuit breaker that aborts the pipeline on a critical detection — **gap** (T14).

Gate path, request -> response: input validation -> event/chunk injection screen -> grounding check
-> policy allow-list -> human approval. The weakest quadrant today is **responsive**: detection and
blocking exist, but an automatic abort/rollback path is not wired (documented as T14).

## OWASP overlay: Top 10 LLM and Top 10 Agentic on the real components

Each risk is placed on the concrete repo component where its control belongs, with the control in
place or the gap. Detailed red-team procedures for these overlays are in the OWASP GenAI Red Teaming
Guide (pp. 45-46).

### OWASP Top 10 for LLM (2025/2026)

| Risk | Component (`src/...`) | Control / gap |
| --- | --- | --- |
| LLM01 Prompt injection | input validator + retriever: `validation/injection_guard.py`, `agents/investigator.py` | event + chunk screening; invisible-char stripping (T10) |
| LLM02 Sensitive info disclosure | output + input: `validation/grounding.py`, `validation/input_validation.py` | grounding guard; PII redaction is a **gap** (T19) |
| LLM03 Supply chain | models/corpus: `rag/indexing.py`, `app/adapters/local/corpus_loader.py` | pinned model refs; curated local corpus; signing is a **gap** |
| LLM04 Data/model poisoning | corpus/index: `rag/bm25_index.py`, `rag/hybrid.py` | injection screen on retrieved chunks; corpus is read-only |
| LLM05 Improper output handling | agent bus: `investigation/orchestrator.py`, `agents/remediator.py` | typed handoffs; args filtered to tool schema |
| LLM06 Excessive agency | orchestrator/policy: `investigation/approval.py` | allow-list + HITL gate outside the LLM |
| LLM07 System prompt leakage | prompts: `triage_copilot/prompts/*.py` | prompts carry no secrets; data passed as delimited blocks (T09) |
| LLM08 Vector/embedding weaknesses | vector DB: `rag/dense_index.py`, `rag/metadata_filter.py` | metadata filter + per-doc cap; local store |
| LLM09 Misinformation | output: `validation/grounding.py`, `agents/judge.py` | grounding judge; hedged-hypothesis prompt |
| LLM10 Unbounded consumption | entrypoint: `app/api/main.py`, `investigation/orchestrator.py` | `max_iterations`; rate limiting is a **gap** (T17) |

### OWASP Top 10 Agentic (ASI01-ASI10)

| Risk | Component (`src/...`) | Control / gap |
| --- | --- | --- |
| ASI01 Agent goal/instruction hijack | planner: `agents/planner.py` | plan built from alert fields; output consumed as data |
| ASI02 Tool misuse | remediator/tools: `agents/remediator.py`, `investigation/tools.py` | tool + parameter allow-list |
| ASI03 Excessive agency / privilege | policy gate: `investigation/approval.py` | least privilege + HITL |
| ASI04 Resource overload | orchestrator: `investigation/orchestrator.py` | `max_iterations`; token/rate caps are a **gap** (T17) |
| ASI05 Unexpected code/RCE on tools | MCP: `app/adapters/local/mcp_server.py`, `mock_tools.py` | tools are mocked, no shell; description scan (T16); sandbox is a **gap** (T20) |
| ASI06 Memory/context poisoning | retrieval context: `agents/investigator.py`, `rag/hybrid.py` | no cross-session memory; chunks screened before use |
| ASI07 Insecure inter-agent comms | orchestrator handoffs: `investigation/orchestrator.py` | typed dataclass handoffs; full contract validation is a **gap** (T07) |
| ASI08 Repudiation / untraceability | audit: `app/adapters/local/audit.py` | per-step `execution_id` audit trail |
| ASI09 Identity/trust abuse | tool registry: `investigation/tools.py` | only registered tools are callable |
| ASI10 Human-trust manipulation | report/HITL: `agents/judge.py`, `investigation/approval.py` | grounding status shown to analyst before approval |

Every LLM01-LLM10 and ASI01-ASI10 risk is placed on a real component with a control or an explicit gap.
