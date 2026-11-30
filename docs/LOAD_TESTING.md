# Profiling and load testing

Optimizations (model tiering, caching, async subquestions) must be justified with numbers, not
intuition. `scripts/loadtest.py` is a concurrent client that drives a batch of alert fixtures
through the pipeline and reports where the time goes and how the system degrades under load. The
reusable core is `src/app/eval/loadtest.py` (it reuses the P50/P95/P99 helpers from
`eval/metrics.py`).

## Running

```bash
# One level of concurrency, one run per fixture
python scripts/loadtest.py --concurrency 4

# Concurrency sweep to see degradation
python scripts/loadtest.py --sweep 1,2,4,8 --total 8

# Exercise the harness without Ollama/models (stub handler sleeps 150 ms)
python scripts/loadtest.py --synthetic 150 --sweep 1,4,16 --total 32
```

The pipeline is **warm-loaded once** (store, re-ranker, LLM client) and reused for every run — the
model is never reloaded per request, which would dominate latency.

## Reading the output

```
concurrency=  4  ok=8/8 errors=0  rps=1.90  p50=1850ms p95=3200ms p99=3200ms  llm_share=78% bottleneck=llm
```

- **p50 / p95 / p99** — end-to-end latency per investigation. p95/p99 are the tail users feel; a
  wide gap from p50 means some alerts (more subquestions, re-investigation loops) are much slower.
- **rps** — throughput: completed investigations per second at that concurrency.
- **llm_share / bottleneck** — the fraction of end-to-end latency spent inside the LLM (from the
  per-run `llm_ms` the orchestrator's metering records) vs retrieval/rerank/other. This is the key
  profiling signal: if `llm_share` is high, the wins are model tiering (CLASE4-T01), prompt/response
  caching (T03) and async subquestions (T07); if it is low, the bottleneck is retrieval/rerank and
  the wins are index segmentation (T14) and tool caching (T09).

## The sweep (degradation)

Running `--sweep 1,2,4,8` shows how latency and throughput move as concurrency rises. On a single
local Ollama, throughput plateaus quickly and p95 climbs once concurrency exceeds what the backend
serves in parallel — that ceiling is the capacity signal and the argument for a bounded
`max_workers` (orchestration config) and, in production, for batching / more replicas. The final
line prints the p95 degradation factor from the lowest to the highest concurrency in the sweep.

## Before/after

Record a baseline (`--json > baseline.json`), apply an optimization (enable caching, tiering, or
`parallel_subquestions`), and re-run to compare p95 and rps on the same fixtures.
