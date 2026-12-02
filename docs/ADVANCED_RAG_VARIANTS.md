# Advanced RAG variants and run registration

Two things for the final report: (a) where this project sits in the catalogue of advanced
RAG variants from class 1, and which ones apply to the security domain, and (b) how to
register evaluation runs with MLflow so pipeline versions are comparable — leaning on the
tracer already in the repo.

## Variants, applied to secops-rag-copilot

| Variant | What it adds | Fit here | Status in this repo |
| --- | --- | --- | --- |
| **Modular RAG** | Swappable pre-/post-retrieval stages | Core shape of the project | **Adopted** — hexagonal ports, stages in `rag/` (chunking → hybrid → fusion → rerank → metadata filter). |
| **Agentic RAG** | A manager agent drives retrieval/tools | Matches a SOC triage workflow | **Adopted** — planner → investigator → judge → remediator (`investigation/orchestrator.py`), tools via MCP. |
| **Corrective RAG (CRAG)** | A quality evaluator re-queries when evidence is weak | The judge already scores evidence | **Partially adopted** — the cheap cross-encoder threshold + `replan` loop is a CRAG-style corrector (`docs/COGNITIVE_LOOP.md`). |
| **Self-RAG** | Model emits reflection/critique tokens to decide retrieval and grounding | Grounding matters for a security report | **Approximated** — grounding is enforced by a separate judge pass (`validation/grounding.py`) rather than reflection tokens, which a small local model does not emit reliably. |
| **Multi-hop** | Chain sub-queries whose answers feed the next | Some incidents need chained lookups | **Partial** — decomposition exists (planner + `rag/query_transform.py`), but hops are retrieved in parallel, not sequentially chained. |
| **Speculative RAG** | A small drafter proposes, a larger model verifies | Latency optimisation | **Not adopted** — overlaps with the existing cheap-judge-first cost strategy (`docs/COST_LATENCY.md`); not worth the extra model. |
| **Graph RAG** | Build a knowledge graph over the corpus | MITRE is highly related (techniques ↔ tactics ↔ mitigations) | **Deferred** — attractive for MITRE's structure, but the corpus is small and the metadata filter already gives technique/source scoping; revisit if the corpus grows. |

Net: the project is **Modular + Agentic RAG with a CRAG-style corrective loop**. The
honest gaps for the report are sequential multi-hop and Graph RAG, both deferred for corpus
size, not capability.

## Registering runs with MLflow

The optional tracer (`app/adapters/local/mlflow_tracer.py`) already logs a run to a local
file store (`file:./mlruns`, no API key, no network). It is a **swappable port**: absent the
dependency, `build_tracer` returns a no-op and nothing changes. To use it for pipeline
comparison, log the evaluation metrics (CLASE1-T13 retrieval + CLASE1-T19 generation/
robustness) per pipeline version:

- **params** — the config that defines the version: model, backend, `top_retrieve`,
  `top_final`, `rrf_k`, `per_doc_cap`, and the `query_transform` flags. Flipping a flag and
  re-running produces a comparable run.
- **metrics** — retrieval (`app/eval/metrics.py`: P@k, R@k, nDCG, MRR, pre/post re-rank) and
  report quality (`app/eval/report_quality.py`: citation accuracy, coverage, faithfulness,
  refusal rate, citation consistency, injection resistance).
- **artifacts** — the generated report and the per-agent ReAct trace
  (`mlflow_tracer.log_investigation` already packages these).

Install and inspect:

```bash
pip install -r requirements-mlflow.txt
mlflow ui   # browse runs; compare metrics across query_transform on/off, pre/post re-rank
```

### Decision

MLflow stays **optional and off by default**: a local, dependency-light run log that is
useful when sweeping config (e.g. measuring the CLASE1-T16 query-transform flags against the
goldens), without adding a required service to the deploy. Cookiecutter is provided as a
separate standardiser under `templates/cookiecutter-secops-rag/`, not wired into this repo's
build.
