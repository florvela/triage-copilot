# Evolutionary cross-investigation memory

Alert investigations repeat. This layer accumulates knowledge across investigations: each closed
case is distilled into a compact record (MITRE technique(s), key entities, the triage decision and
the actions taken) and persisted per user. Before a new investigation the agent recalls analogous
past cases and injects them as **advisory context**, so a similar alert reuses a prior finding
instead of recomputing the whole RAG.

Default **OFF**: without `investigation_memory.enabled` no prior-case context is injected and
nothing is persisted.

## How it works

- **Store:** built on the per-user scratchpad (`app/adapters/local/memory_store.py`): per-user
  markdown namespaces with a TTL. Isolation is structural — a recall only ever reads the caller's
  own `user_id` namespace, the primary cross-user exposure control.
- **Evolutionary:** closing a case appends one record; it never reindexes the store.
- **Recall:** the query is built from the alert description, its MITRE techniques and example
  entities (host/user/object). Matching is lexical overlap with a **technique-aware boost**: a
  shared MITRE technique is a strong signal of an analogous case even when wording differs
  (`technique_boost`, default off-path when no techniques are supplied). Recalled cases are fenced
  in a `PRIOR_CASES` data block and cited by `[case:<id>]`.
- **Record:** after a run the decision, confidence, actions and a short gist are stored under the
  user's namespace, tagged with the alert's techniques.

The layer is reused behind an `InvestigationMemoryPort`, so a graph- or vector-backed store (e.g.
the dense index, or a KG) can replace the scratchpad later. It can be exposed over the existing
local MCP server.

## Config

```json
"investigation_memory": {
  "enabled": false,
  "k": 3,
  "technique_boost": 0.25
}
```

Run: `python -m app.cli alert.json --user alice` (records live under
`<log_dir>/investigation_memory/<user>/`). See also `docs/LONG_TERM_MEMORY.md` for the underlying
design.
