# Cost and latency notes

The system is designed to spend compute only where it adds value.

## Model choice by role

- **Deterministic, no tokens:** parsing, chunking, BM25, RRF fusion and metadata filtering cost no
  model calls. The cross-encoder re-ranker runs on CPU.
- **Small LLM:** planner, judge and remediator run on a small local model (via Ollama). They produce
  short JSON.
- **Larger generation only at the end:** only the final report benefits from a more capable model;
  everything upstream stays cheap.

## Reducing work

- **Adaptive retrieval:** if the planner decides the alert needs no external knowledge, the RAG loop
  is skipped entirely.
- **Bounded iterations:** the planner/investigator loop is capped (`orchestration.max_iterations`)
  to avoid unbounded retries.
- **Re-ranking depth:** retrieve a wider set (`top_retrieve`) but only re-rank down to `top_final`,
  keeping the LLM context small.

## Per-run instrumentation

The orchestrator wraps the shared LLM client in `MeteredLLM` (`llm/metering.py`), so every run
counts its LLM calls and accumulated latency. The totals are logged at the end of the run
(`[exec] done: ... LLM calls=N, total_ms=...`), written to the audit `completed` event
(`llm_calls`) and returned on `InvestigationResult` (`llm_calls`, `llm_ms`). A full run with
retrieval makes ≈ 5 LLM calls (planner + report + judge + remediator + closure); without retrieval
≈ 4 (the investigator/judge pass is skipped). Token counts are backend-dependent and not tracked
uniformly (the native Ollama backend does not expose them), so only call count and wall-clock
latency are instrumented.

## Latency, by stage

Measure with the CLI (step 5 of the local testing guide) or the API. The dominant costs are:

1. One-time model load at startup (embeddings + cross-encoder), amortised across requests.
2. Embedding + re-ranking per query (CPU-bound, sub-second for this corpus).
3. LLM calls (planner, report, judge, remediator) — the largest variable cost; scales with the
   local model size.

## Remediation / MCP layer

The Remediator adds one more LLM call, and the tool layer adds a hop per action. As noted in class,
MCP is "a layer on top of layers" — each adds latency — so in production the tool calls would run
asynchronously and slow tools would be batched or backgrounded. Here the tools are mocked and return
immediately, so the only added cost is the single Remediator LLM call. Destructive actions are gated
by human approval, so they do not run autonomously.

## RAG vs. fine-tuning

The knowledge corpus changes over time (new techniques, playbooks, incidents) and the system must
cite its sources. Both argue for retrieval at inference time rather than fine-tuning, which would be
expensive to refresh and would not provide citations.
