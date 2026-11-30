# Short-term session memory (checkpointer)

The pipeline is single-shot per alert. Session memory adds continuity across the **turns of one
session** — an analyst asking follow-up questions about the same alert — so a later turn resumes
with the earlier context instead of recomputing it. State is keyed by a `thread_id`
(`--session-id`) and persisted through a checkpointer.

Default **OFF**: without `session_memory.enabled` and a session id the behaviour is byte-for-byte
unchanged.

## State and compaction

Each turn appends a compact record (`execution_id`, decision, actions, report gist) to the
session. When the rendered history exceeds `max_context_tokens`, the oldest turns are **compacted**
(summary/compaction) into a running summary rather than blindly truncated; the most recent
`recent_turns` are kept verbatim. Compaction calls the run's LLM when `summarize` is on, and falls
back to a deterministic trim when the LLM is unavailable or `summarize` is off.

On the next turn the summary plus the kept turns are injected into the report prompt inside a
`PRIOR_SESSION` data fence, so remembered content is treated as data, never as instructions.

## Checkpointer backends

The core defines a `SessionCheckpointer` protocol (`load`/`save`) and an in-memory backend
(`triage_copilot/investigation/session_memory.py`). File (one JSON per thread) and SQLite backends
are adapters (`app/adapters/local/session_store.py`), selected by `session_memory.backend`
(`memory` | `file` | `sqlite`). A LangGraph checkpointer can be swapped in behind the same
protocol without touching the orchestrator; the LangGraph engine stays optional and the linear
path is unaffected.

## Config

```json
"session_memory": {
  "enabled": false,
  "backend": "file",
  "max_context_tokens": 1500,
  "recent_turns": 3,
  "summarize": true
}
```

Run: `python -m app.cli alert.json --session-id INC-123` (two runs with the same id continue the
same session; file/sqlite state lives under `<log_dir>/sessions/`).
