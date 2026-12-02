# Evaluating a local, free GraphRAG variant (clase6-T18)

The original GraphRAG pipeline (LLM extraction → Leiden communities → community summaries →
map-reduce) is slow and the graphs are hard to maintain. Lighter open-source variants exist:
**LightRAG**, **FastGraphRAG**, **Fast Think-on-Graph**. This note records the evaluation and
the decision for `secops-rag-copilot`, which is local and free with a slow LLM (Ollama).

## Candidates

| Variant        | Backend                | Local/free | Notes |
|----------------|------------------------|------------|-------|
| LightRAG (HKU) | own store + any LLM/emb | yes (Ollama) | Dual-level (local/global) retrieval; incremental insert; pluggable LLM + embeddings. |
| FastGraphRAG   | own store + any LLM     | yes        | PageRank-guided retrieval; fewer LLM calls than vanilla GraphRAG. |
| Fast ToG       | reasons over an existing KG | yes    | Needs a pre-built KG; closer to a traversal strategy than an indexer. |

## Comparison axes (vs the in-house T01 store)

- **Indexing time**: the variants still call the LLM per chunk for extraction, so on Ollama the
  cost is comparable to our own extractor; the win is in retrieval/community efficiency, not
  extraction.
- **Relation quality**: LightRAG/FastGraphRAG extract free-form entities and relations; our T01
  store additionally encodes *structural, LLM-free* edges (MITRE subtechnique→parent→tactic,
  technique→playbook/runbook/incident) that are exact and need no model. The LLM extractor
  (T02) layers domain entities (TOOL/IOC/RESPONSE_ACTION/ASSET) on top.
- **Maintenance**: both support incremental insert; our T19 maintainer gives an auditable delta
  per iteration, which matters for a SOC audit trail.

## Spike

`src/app/eval/graphrag_spike.py` runs LightRAG over a slice of the corpus against Ollama. It is
import-guarded: without `lightrag-hku` installed it prints install instructions and exits, so
it never affects the app or the test suite. It is a reference runner, executed manually.

## Decision — adapt, don't adopt wholesale

Keep the in-house `GraphStorePort` + `InMemoryGraphStore` as the implementation, because:

1. The structural, deterministic edges from the MITRE taxonomy are the highest-signal part of
   this corpus and need no LLM — a generic variant would re-extract them less reliably.
2. The explainability/audit requirements (T09, T19) are served directly by our typed nodes/edges
   and delta log.
3. `GraphStorePort` keeps the door open: a production deployment can back the same port with
   LightRAG or Neo4j without touching the retriever (`rag.hybrid`) or the agents.

LightRAG remains the recommended drop-in if the corpus grows large enough that the dual-level
retriever's efficiency outweighs the loss of exact structural edges.
