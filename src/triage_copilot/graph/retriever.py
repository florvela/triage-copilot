"""Graph retrieval branch for the hybrid retriever (T07).

Given the query and/or the alert's MITRE techniques, seed nodes in the graph, expand to their
N-hop neighbours, and emit the chunk ids of the documents reachable that way as one more
ranked list for RRF. With the graph branch disabled (default) the retriever is byte-for-byte
unchanged — see ``rag.hybrid._fused_candidates``.
"""

from __future__ import annotations

from triage_copilot.graph.store import InMemoryGraphStore


def _doc_to_chunk_ids(rag_chunks) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for chunk in rag_chunks:
        index.setdefault(chunk.doc_id, []).append(chunk.id)
    return index


def _seed_nodes(
    graph: InMemoryGraphStore, query: str, tecnicas: list[str] | None
) -> list[str]:
    seeds: list[str] = []
    for technique in tecnicas or []:
        if graph.has_node(technique):
            seeds.append(technique)
    # Keyword seeds: match query terms against node labels (cheap, deterministic).
    if query:
        lowered = query.lower()
        for node in graph.nodes():
            label = (node.label or node.id).lower()
            if label and label in lowered and node.id not in seeds:
                seeds.append(node.id)
    return seeds


def graph_candidate_chunk_ids(
    graph: InMemoryGraphStore,
    rag_chunks,
    query: str,
    tecnicas: list[str] | None,
    hops: int = 1,
    top: int = 20,
) -> list[str]:
    """Return a ranked list of chunk ids from the graph branch (closest seeds first)."""
    seeds = _seed_nodes(graph, query, tecnicas)
    if not seeds:
        return []

    doc_chunks = _doc_to_chunk_ids(rag_chunks)
    ordered_docs: list[str] = []
    seen: set[str] = set()

    def emit(node_id: str) -> None:
        node = graph.get_node(node_id)
        doc_id = node.attrs.get("source_doc_id") if node else None
        doc_id = doc_id or node_id
        if doc_id in doc_chunks and doc_id not in seen:
            seen.add(doc_id)
            ordered_docs.append(doc_id)

    for seed in seeds:
        emit(seed)
    for seed in seeds:
        for neighbour in graph.neighbors(seed, hops=hops):
            emit(neighbour)

    chunk_ids: list[str] = []
    for doc_id in ordered_docs:
        chunk_ids.extend(doc_chunks.get(doc_id, []))
    return chunk_ids[:top]


def related_entities(graph: InMemoryGraphStore, technique_id: str, hops: int = 2) -> dict:
    """Entities related to a MITRE technique (clase4-T15 tool surface).

    Returns the related techniques, playbooks, runbooks and incidents reachable from the
    technique node, grouped by node type. Complements the hybrid RAG retriever; it does not
    replace it.
    """
    if not graph.has_node(technique_id):
        return {"technique": technique_id, "related": {}}
    grouped: dict[str, list[str]] = {}
    for neighbour in graph.neighbors(technique_id, hops=hops):
        node = graph.get_node(neighbour)
        if node is None:
            continue
        grouped.setdefault(node.type, []).append(node.label or node.id)
    return {"technique": technique_id, "related": {k: sorted(v) for k, v in grouped.items()}}
