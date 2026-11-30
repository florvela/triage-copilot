# Long-term memory design (cross-investigation recall)

Long-term memory = the set of past investigations persisted in a global store, **segmented per
user**, retrieved by semantic search, with a TTL to expire stale memories. It lets the copilot reuse
findings from earlier alerts of the same MITRE technique without leaking data between analysts or
tenants.

## Design

- **What is stored:** a short summary per completed investigation (technique(s), verdict, key
  evidence doc_ids, actions taken), not the full transcript. One record per `investigation_id`.
- **Segmentation key:** `user_id` (analyst or tenant). Every write and every read is scoped to one
  `user_id`; a user can only ever read their own namespace. This is the primary cross-user exposure
  control — isolation is structural (separate namespaces), not a filter the caller may forget.
- **Retrieval:** semantic search over the stored summaries. The reference implementation uses a
  dependency-light lexical overlap scorer; in production this reuses the dense index
  (`rag/dense_index.py`) so recall is embedding-based.
- **TTL:** records older than a configurable age are pruned on access, so the store does not grow
  unbounded and old context does not resurface.

## Two implementation options

1. **Scratchpad (implemented here):** per-user markdown files in a workspace directory
   (`app/adapters/local/memory_store.py`). Simple, local, free, inspectable — the "scratchpad"
   pattern of the class. Good for a single-node local deployment.
2. **Store (prod option):** a vector store (pgvector / the existing dense index) keyed by
   `(user_id, investigation_id)` with metadata filters, for multi-node deployments and larger
   history.

## Cross-user exposure risks and mitigations

- **Risk:** one analyst recalling another analyst's investigations (data leak across tenants).
  **Mitigation:** hard namespace per `user_id`; `recall` never reads outside the caller's namespace
  (`tests/test_memory_store.py` asserts isolation between two users).
- **Risk:** stale or poisoned memory steering a new investigation.
  **Mitigation:** TTL pruning, and summaries are treated as untrusted context (the same injection
  guard that screens corpus chunks applies before a recalled summary reaches an LLM).
- **Risk:** unbounded growth. **Mitigation:** TTL + summary-only storage (no raw transcripts).

## Reference implementation

`app/adapters/local/memory_store.py` provides `ScratchpadMemory` with `remember(...)`,
`recall(...)` (lexical top-k, own namespace only) and TTL pruning. It is intentionally **not wired
into the orchestrator** yet — it is the minimal, isolated building block; integrating recall into
the planner (prime subquestions with prior findings) is the follow-up.
