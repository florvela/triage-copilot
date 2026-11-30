# Context engineering map

Context engineering = providing the right information and tools at the right moment. The grounded
report is the product of assembling these layers well per alert. This maps each layer of the class
to its concrete module in the copilot, and flags the weak or missing ones.

## Prompt engineering vs context engineering

Prompt engineering tunes a static instruction string. Context engineering assembles a *dynamic*
context per request — system prompt + memory + retrieved evidence + the user query + the available
tools + the expected structured output. In a reactive SOC copilot a fixed mega-prompt is not enough:
what the model needs changes with every alert (technique, event fields, which tools the role may
use), so the orchestrator composes the context at run time.

## Layer → module

| Context layer | Where it lives | State |
| --- | --- | --- |
| System prompt (static) | `prompts/planner.py`, `prompts/judge.py`, `prompts/remediator.py`, `prompts/report.py` | solid |
| User prompt / query | the SIEM alert, validated + normalised in `validation/input_validation.py` | solid |
| RAG (retrieved evidence) | `rag/*` via `agents/investigator.py`, on-demand filters (technique / source) | solid |
| Tools available | `investigation/tools.py` + `app/adapters/local/mock_tools.py`; MCP in `mcp_server.py`; role-filtered by `tool_access.py`; discovery in `tool_discovery.py` | solid |
| Structured output | Pydantic `Alert` + JSON contracts in planner/judge/remediator (retry on invalid) | solid |
| Untrusted-content fencing | `orchestrator._report_prompt` fences event/evidence as data; `validation/injection_guard.py` screens it | solid |
| Short-term memory (session) | — (single-shot pipeline today) | missing — T15 |
| Long-term memory (cross-investigation) | `app/adapters/local/memory_store.py` (scratchpad, per-user, TTL) | partial — built, not wired (T16) |

## Gaps (prioritised, referencing this backlog)

1. **Short-term/session memory (T15)** — missing. The pipeline is single-shot; a follow-up question
   on the same alert recomputes from scratch. Needs a checkpointer keyed by `thread_id` with
   summary/compaction. (Deferred: new subsystem.)
2. **Long-term memory wiring (T16)** — the scratchpad store exists and is isolated per user, but is
   not yet consulted by the planner to prime subquestions with prior findings.
3. **Per-agent structured contracts as Pydantic (T05)** — tool args and the alert are Pydantic;
   inter-agent payloads are still dataclasses + hand-written JSON. (Deferred: broad refactor.)
4. **Token-budget awareness** — the per-run meter (`llm/metering.py`, T02) counts calls/latency but
   not tokens; a context-window budget with compaction depends on token accounting the local
   backend does not expose uniformly.
