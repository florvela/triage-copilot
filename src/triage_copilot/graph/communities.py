"""Community detection over the knowledge graph (T04).

Community detection partitions the graph by connectivity patterns — it is NOT clustering of
embeddings (which partitions a vector space by attribute similarity). Grouping techniques and
responses into communities (by tactic, attack type, campaign) lets the investigator reason at
the "big picture" level instead of node by node.

The GraphRAG paper uses Leiden. We try, in order of preference and falling back when a
dependency is absent so the suite runs with none installed:

1. Leiden   — ``igraph`` + ``leidenalg``      (requirements-graph.txt)
2. Louvain  — ``networkx`` + ``python-louvain``
3. greedy modularity — ``networkx`` only
4. label propagation — pure Python, deterministic, no dependency (always available)

The partition is reproducible (fixed seed) and persisted as a ``community`` attribute on each
node.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from triage_copilot.graph.store import InMemoryGraphStore

logger = logging.getLogger(__name__)


@dataclass
class CommunityResult:
    assignments: dict[str, int]  # node id -> community id
    method: str

    @property
    def communities(self) -> dict[int, list[str]]:
        out: dict[int, list[str]] = {}
        for node_id, cid in sorted(self.assignments.items()):
            out.setdefault(cid, []).append(node_id)
        return out


def detect_communities(store: InMemoryGraphStore, seed: int = 42) -> CommunityResult:
    for detector in (_leiden, _louvain, _greedy_modularity):
        try:
            assignments, method = detector(store, seed)
        except ImportError:
            continue
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("community detector %s failed: %s", detector.__name__, exc)
            continue
        if assignments:
            _persist(store, assignments)
            return CommunityResult(assignments=assignments, method=method)

    assignments = _label_propagation(store, seed)
    _persist(store, assignments)
    return CommunityResult(assignments=assignments, method="label_propagation")


def _persist(store: InMemoryGraphStore, assignments: dict[str, int]) -> None:
    for node in store.nodes():
        node.attrs["community"] = assignments.get(node.id, -1)


def _canonicalize(raw: dict[str, int]) -> dict[str, int]:
    """Re-number community ids to a stable 0..n-1 ordered by the smallest member id."""
    groups: dict[int, list[str]] = {}
    for node_id, cid in raw.items():
        groups.setdefault(cid, []).append(node_id)
    ordered = sorted(groups.items(), key=lambda kv: min(kv[1]))
    remap = {old: new for new, (old, _) in enumerate(ordered)}
    return {node_id: remap[cid] for node_id, cid in raw.items()}


def _leiden(store: InMemoryGraphStore, seed: int) -> tuple[dict[str, int], str]:
    import igraph as ig
    import leidenalg

    node_ids = [n.id for n in store.nodes()]
    index = {nid: i for i, nid in enumerate(node_ids)}
    edges = [(index[e.source], index[e.target]) for e in store.edges()]
    graph = ig.Graph(n=len(node_ids), edges=edges)
    partition = leidenalg.find_partition(
        graph, leidenalg.ModularityVertexPartition, seed=seed
    )
    raw = {node_ids[i]: membership for i, membership in enumerate(partition.membership)}
    return _canonicalize(raw), "leiden"


def _louvain(store: InMemoryGraphStore, seed: int) -> tuple[dict[str, int], str]:
    import community as community_louvain  # python-louvain

    graph = store.to_networkx()
    raw = community_louvain.best_partition(graph, random_state=seed)
    return _canonicalize(raw), "louvain"


def _greedy_modularity(store: InMemoryGraphStore, seed: int) -> tuple[dict[str, int], str]:
    import networkx as nx
    from networkx.algorithms.community import greedy_modularity_communities

    graph = store.to_networkx()
    if graph.number_of_edges() == 0:
        raise ValueError("no edges")
    groups = greedy_modularity_communities(graph)
    raw = {node: cid for cid, members in enumerate(groups) for node in members}
    return _canonicalize(raw), "greedy_modularity"


def _label_propagation(store: InMemoryGraphStore, seed: int, max_iter: int = 50) -> dict[str, int]:
    """Deterministic synchronous label propagation (no dependency).

    Each node adopts the most frequent label among its neighbours, ties broken by the
    smallest label id. Deterministic given the node ordering, so reproducible across runs.
    """
    node_ids = sorted(n.id for n in store.nodes())
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    for edge in store.edges():
        adj[edge.source].append(edge.target)
        adj[edge.target].append(edge.source)

    labels = {nid: i for i, nid in enumerate(node_ids)}
    for _ in range(max_iter):
        changed = False
        for nid in node_ids:
            neighbours = adj[nid]
            if not neighbours:
                continue
            counts: dict[int, int] = {}
            for nbr in neighbours:
                counts[labels[nbr]] = counts.get(labels[nbr], 0) + 1
            best = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
            if best != labels[nid]:
                labels[nid] = best
                changed = True
        if not changed:
            break
    return _canonicalize(labels)
