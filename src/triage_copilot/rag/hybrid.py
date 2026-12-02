from __future__ import annotations

from dataclasses import dataclass

from triage_copilot.config import PipelineConfig
from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.fusion import reciprocal_rank_fusion
from triage_copilot.rag.metadata_filter import allowed_ids


@dataclass
class ScoredChunk:
    chunk: Chunk
    score: float


def _fused_candidates(
    store,
    query: str,
    cfg: PipelineConfig,
    tecnicas: list[str] | None,
    fuentes: list[str] | None,
    transformer=None,
    graph=None,
) -> list[Chunk]:
    r = cfg.retrieval
    # Query transformation (rewriting / decomposition / HyDE). With no transformer, or
    # with its flags off, this is just ``[query]`` and the fusion below is unchanged.
    queries = transformer.expand(query) if transformer is not None else [query]

    allow = None
    if tecnicas or fuentes:
        allow = allowed_ids(store.chunks.values(), tecnicas=tecnicas, fuentes=fuentes)

    def filtered_ids(ids: list[str]) -> list[str]:
        return ids if allow is None else [i for i in ids if i in allow]

    ranked_lists: list[list[str]] = []
    for q in queries:
        ranked_lists.append(filtered_ids([i for i, _ in store.bm25.search(q, r.top_retrieve)]))
        ranked_lists.append(filtered_ids([i for i, _ in store.dense.search(q, r.top_retrieve)]))

    # Graph branch (T07): one more ranked list fused into the RRF. Only active when a graph
    # store is supplied AND the flag is on; otherwise retrieval is identical to before.
    if graph is not None and cfg.graph.retrieval_enabled:
        from triage_copilot.graph.retriever import graph_candidate_chunk_ids

        seeds = tecnicas if cfg.graph.seed_from_mitre else None
        graph_ids = graph_candidate_chunk_ids(
            graph, store.chunks.values(), query, seeds, hops=cfg.graph.hops, top=cfg.graph.top
        )
        ranked_lists.append(filtered_ids(graph_ids))

    fused = reciprocal_rank_fusion(ranked_lists, r.rrf_k)
    return [store.chunks[i] for i, _ in fused if i in store.chunks]


def retrieve(
    store,
    reranker,
    query: str,
    cfg: PipelineConfig,
    tecnicas: list[str] | None = None,
    fuentes: list[str] | None = None,
    top_final: int | None = None,
    transformer=None,
    graph=None,
) -> list[ScoredChunk]:
    limit = top_final if top_final is not None else cfg.retrieval.top_final
    candidates = _fused_candidates(store, query, cfg, tecnicas, fuentes, transformer, graph)
    ranked = reranker.rerank(query, candidates, limit, cfg.retrieval.per_doc_cap)
    return [ScoredChunk(chunk=chunk, score=score) for chunk, score in ranked]


def retrieve_stages(
    store,
    reranker,
    query: str,
    cfg: PipelineConfig,
    tecnicas: list[str] | None = None,
    fuentes: list[str] | None = None,
    top_final: int | None = None,
    graph=None,
) -> tuple[list[Chunk], list[ScoredChunk]]:
    """Return the fused candidates (pre re-ranking) and the reranked result (post)."""
    limit = top_final if top_final is not None else cfg.retrieval.top_final
    candidates = _fused_candidates(store, query, cfg, tecnicas, fuentes, graph=graph)
    ranked = reranker.rerank(query, candidates, limit, cfg.retrieval.per_doc_cap)
    post = [ScoredChunk(chunk=chunk, score=score) for chunk, score in ranked]
    return candidates, post
