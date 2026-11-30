from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass
class GraphNode:
    id: str
    type: str
    label: str = ""
    attrs: dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    source: str
    target: str
    relation: str
    attrs: dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.source, self.target, self.relation)


@runtime_checkable
class GraphStorePort(Protocol):
    """A typed knowledge-graph store.

    The local adapter keeps the graph in memory and serialises to JSON. A production
    adapter (Neo4j, Neptune, LightRAG) would implement the same contract.
    """

    def upsert_node(self, node: GraphNode) -> None: ...

    def upsert_edge(self, edge: GraphEdge) -> None: ...

    def get_node(self, node_id: str) -> GraphNode | None: ...

    def nodes(self) -> list[GraphNode]: ...

    def edges(self) -> list[GraphEdge]: ...

    def neighbors(
        self, node_id: str, hops: int = 1, relations: list[str] | None = None
    ) -> list[str]: ...

    def remove_node(self, node_id: str) -> None: ...

    def to_json(self) -> dict[str, Any]: ...
