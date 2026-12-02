from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

from triage_copilot.graph.ports import GraphEdge, GraphNode


class InMemoryGraphStore:
    """Pure-Python local implementation of ``GraphStorePort``.

    Nodes are stored by id, edges deduplicated by ``(source, target, relation)``. An
    undirected adjacency index backs neighbour expansion. The graph serialises to a plain
    JSON dict so it can be persisted and reloaded without recomputing (see ``save``/``load``).
    No third-party dependency is required; ``to_networkx`` is offered only when the optional
    ``networkx`` package is installed.
    """

    def __init__(self) -> None:
        self._nodes: dict[str, GraphNode] = {}
        self._edges: dict[tuple[str, str, str], GraphEdge] = {}
        self._adj: dict[str, set[str]] = {}

    def upsert_node(self, node: GraphNode) -> None:
        existing = self._nodes.get(node.id)
        if existing is None:
            self._nodes[node.id] = node
            self._adj.setdefault(node.id, set())
            return
        # Merge: keep the first label/type, fold in new attributes.
        existing.attrs.update(node.attrs)
        if not existing.label and node.label:
            existing.label = node.label

    def upsert_edge(self, edge: GraphEdge) -> None:
        for endpoint in (edge.source, edge.target):
            if endpoint not in self._nodes:
                self.upsert_node(GraphNode(id=endpoint, type="UNKNOWN", label=endpoint))
        existing = self._edges.get(edge.key)
        if existing is None:
            self._edges[edge.key] = edge
        else:
            existing.attrs.update(edge.attrs)
        self._adj[edge.source].add(edge.target)
        self._adj[edge.target].add(edge.source)

    def get_node(self, node_id: str) -> GraphNode | None:
        return self._nodes.get(node_id)

    def nodes(self) -> list[GraphNode]:
        return list(self._nodes.values())

    def edges(self) -> list[GraphEdge]:
        return list(self._edges.values())

    def has_node(self, node_id: str) -> bool:
        return node_id in self._nodes

    def degree(self, node_id: str) -> int:
        return len(self._adj.get(node_id, ()))

    def neighbors(
        self, node_id: str, hops: int = 1, relations: list[str] | None = None
    ) -> list[str]:
        """Breadth-first neighbours up to ``hops`` away (undirected traversal).

        ``relations`` optionally restricts traversal to edges of those relation types.
        The seed node itself is not returned; results are ordered by increasing distance,
        ties broken by node id for reproducibility.
        """
        if node_id not in self._nodes:
            return []
        allowed = set(relations) if relations else None
        rel_adj = self._adj if allowed is None else self._relation_adjacency(allowed)
        seen = {node_id}
        order: list[str] = []
        frontier: deque[tuple[str, int]] = deque([(node_id, 0)])
        while frontier:
            current, depth = frontier.popleft()
            if depth >= hops:
                continue
            for nbr in sorted(rel_adj.get(current, ())):
                if nbr not in seen:
                    seen.add(nbr)
                    order.append(nbr)
                    frontier.append((nbr, depth + 1))
        return order

    def _relation_adjacency(self, relations: set[str]) -> dict[str, set[str]]:
        adj: dict[str, set[str]] = {n: set() for n in self._nodes}
        for edge in self._edges.values():
            if edge.relation in relations:
                adj[edge.source].add(edge.target)
                adj[edge.target].add(edge.source)
        return adj

    def remove_node(self, node_id: str) -> None:
        if node_id not in self._nodes:
            return
        del self._nodes[node_id]
        self._adj.pop(node_id, None)
        for nbrs in self._adj.values():
            nbrs.discard(node_id)
        self._edges = {
            key: edge
            for key, edge in self._edges.items()
            if edge.source != node_id and edge.target != node_id
        }

    def remove_edge(self, source: str, target: str, relation: str) -> None:
        self._edges.pop((source, target, relation), None)
        self._reindex_adjacency()

    def _reindex_adjacency(self) -> None:
        self._adj = {n: set() for n in self._nodes}
        for edge in self._edges.values():
            self._adj[edge.source].add(edge.target)
            self._adj[edge.target].add(edge.source)

    def to_json(self) -> dict[str, Any]:
        return {
            "nodes": [
                {"id": n.id, "type": n.type, "label": n.label, "attrs": n.attrs}
                for n in self._nodes.values()
            ],
            "edges": [
                {
                    "source": e.source,
                    "target": e.target,
                    "relation": e.relation,
                    "attrs": e.attrs,
                }
                for e in self._edges.values()
            ],
        }

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "InMemoryGraphStore":
        store = cls()
        for n in data.get("nodes", []):
            store.upsert_node(
                GraphNode(id=n["id"], type=n["type"], label=n.get("label", ""), attrs=n.get("attrs", {}))
            )
        for e in data.get("edges", []):
            store.upsert_edge(
                GraphEdge(
                    source=e["source"],
                    target=e["target"],
                    relation=e["relation"],
                    attrs=e.get("attrs", {}),
                )
            )
        return store

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_json(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "InMemoryGraphStore":
        return cls.from_json(json.loads(Path(path).read_text(encoding="utf-8")))

    def to_networkx(self):
        """Export to a ``networkx.Graph`` when the optional dependency is installed."""
        try:
            import networkx as nx
        except ImportError as exc:  # pragma: no cover - exercised only with the extra
            raise RuntimeError("networkx is not installed (see requirements-graph.txt)") from exc
        g = nx.Graph()
        for node in self._nodes.values():
            g.add_node(node.id, type=node.type, label=node.label, **node.attrs)
        for edge in self._edges.values():
            g.add_edge(edge.source, edge.target, relation=edge.relation, **edge.attrs)
        return g
