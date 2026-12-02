# Graph extraction chunk size — trade-off (clase6-T03)

The LLM entity/relation extraction (`graph.extraction.GraphExtractor`) chunks each document
with its own `graph.chunk_size` (words), independent of the retriever's chunking
(`chunking.max_tokens`). The two have different objectives: the retriever optimises passage
granularity for reranking; extraction optimises how much context the LLM sees per call.

## The trade-off

- **Larger chunks** → fewer LLM calls (cheaper/faster on the local Ollama model) but degraded
  recall of entities that appear near the *start* of the chunk (the GraphRAG paper, p. 16,
  measures "entity references detected" dropping as chunk size grows).
- **Smaller chunks** → more entities detected, but the number of LLM calls — the dominant cost
  on a slow local model — grows roughly linearly.
- **Self-reflection iterations** (`graph.reflection_iterations`) re-run extraction on the same
  chunk to recover missed entities, trading more calls for higher recall.

## Measuring it

`GraphExtractor.enrich_corpus` returns `{"nodes", "edges", "llm_calls"}`. Sweep `chunk_size`
over 600 / 1200 / 2400 with a fixed corpus and a fixed model to produce:

| chunk_size | entities (nodes) | LLM calls | wall time |
|------------|------------------|-----------|-----------|
| 600        | highest          | highest   | highest   |
| 1200       | ~                | ~         | ~         |
| 2400       | lowest           | lowest    | lowest    |

Run it locally with Ollama (the suite uses a deterministic stub, so it does not measure this):

```
# pseudo-runner; needs Ollama up
extractor = GraphExtractor(llm=LocalLLM(...), chunk_size=N)
stats = extractor.enrich_corpus(store, sections)
```

## Chosen value

Default `graph.chunk_size = 1200` words: on this small security corpus it keeps extraction to
a handful of calls per document while still splitting long MITRE prose and multi-section
playbooks, so entities late in a document are not lost to context degradation. Raise it for
very short runbooks (fewer calls, no recall loss) and lower it only if entity recall on long
technique pages proves insufficient. `reflection_iterations` stays at 0 by default to keep the
local indexing cost bounded.
