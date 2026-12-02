# Module responsibility map

Single-responsibility map of the codebase (the "modular monolith" the course asks for). The code is
split into a portable **library** (`src/triage_copilot/`, no I/O, no app imports) and a deployable
**app** layer (`src/app/`, wiring + adapters). The library defines ports (Protocols/dataclasses) and
the app supplies the concrete adapters, so the domain never imports an external SDK directly.

## Library — `src/triage_copilot/`

| File | Single responsibility | Allowed dependencies |
| --- | --- | --- |
| `config.py` | Pydantic config schema (no loading) | pydantic |
| `service.py` | Public entry point re-export (`investigate_alert`) | `investigation` |
| `investigation/models.py` | Domain types `Section`, `Chunk` | stdlib |
| `investigation/ports.py` | Ports: `AuditSink`, `DocRetriever`, `ReportCallback` | stdlib typing |
| `investigation/orchestrator.py` | Multi-agent flow (plan → retrieve → judge → remediate) | agents, rag, validation, ports |
| `investigation/tools.py` | `Tool` / `ToolRegistry` contract (no concrete tools) | stdlib |
| `investigation/approval.py` | Human-in-the-loop + deterministic policy gate | models, tools, ports |
| `rag/chunking.py` | Fixed-size chunking with overlap, metadata preserved | models |
| `rag/bm25_index.py` | Sparse BM25 index (with on-disk cache) | rank_bm25 |
| `rag/dense_index.py` | Dense embedding index (with fingerprinted cache) | sentence-transformers, numpy |
| `rag/fusion.py` | Reciprocal Rank Fusion (`1/(k+rank)`) | stdlib |
| `rag/rerank.py` | Cross-encoder re-ranking + per-doc cap | sentence-transformers |
| `rag/metadata_filter.py` | Allow-list by MITRE technique / source type | models |
| `rag/hybrid.py` | Orchestrate sparse+dense → filter → RRF → rerank | rag.* |
| `rag/indexing.py` | Build `RagStore` and `Reranker` | rag.* |
| `agents/planner.py` | Decompose alert into sub/remediation queries (recursive) | llm, prompts |
| `agents/investigator.py` | Retrieve + screen evidence per query (iterative) | rag, validation |
| `agents/judge.py` | Grounding verdict over the report | llm, prompts |
| `agents/remediator.py` | Turn report into a proposed response plan (function-calling) | llm, prompts, tools |
| `prompts/*.py` | Extracted system prompts (planner, judge, remediator, report) | — |
| `llm/client.py` | `LLMClient` interface + native Ollama backend + `build_llm` | requests |
| `llm/langchain_client.py` | Optional LangChain backend | langchain (optional) |
| `llm/bedrock_client.py` | Optional Bedrock backend | boto3 (optional) |
| `validation/input_validation.py` | Alert schema validation + SIEM normalization | pydantic |
| `validation/injection_guard.py` | Heuristic prompt-injection screening | stdlib |
| `validation/grounding.py` | Grounding enforcement (delegates to Judge) | agents.judge |

## App — `src/app/`

| File | Single responsibility | Allowed dependencies |
| --- | --- | --- |
| `config.py` | Config + env loading (`get_settings`) | triage_copilot.config, dotenv |
| `logging_setup.py` | Colored per-module logging + file handler | stdlib |
| `cli.py` | CLI entrypoint (wire deps, run one alert) | triage_copilot, adapters |
| `api/main.py` | FastAPI endpoint | fastapi, triage_copilot |
| `eval/metrics.py` | Retrieval metrics (P@k, R@k, nDCG, MRR) | stdlib |
| `eval/run.py` | Golden retrieval eval (pre/post re-rank) | eval.metrics, rag |
| `eval/injection_eval.py` | Injection detection eval (detection / FP rate) | validation.injection_guard |
| `adapters/local/corpus_loader.py` | Parse markdown corpus → `RagStore` | rag.indexing |
| `adapters/local/mock_tools.py` | Mocked SOC response tools (no real effects) | investigation.tools |
| `adapters/local/approval.py` | CLI approver (HITL callback) | investigation.approval |
| `adapters/local/audit.py` | JSONL append-only audit sink | stdlib |
| `adapters/local/mcp_server.py` | Optional FastMCP transport for the tools | fastmcp (optional) |

## Dependency rule

The library (`triage_copilot/`) never imports from the app (`app/`). External systems (Ollama,
embeddings, MCP, pgvector) are reached only through a port implemented under `app/adapters/`, so the
domain stays swappable (local ↔ prod) without touching business logic. No file mixes two of the
responsibilities above; retrieval stages are each isolated in their own `rag/` module.
