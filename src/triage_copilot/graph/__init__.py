"""Knowledge graph subsystem for the security corpus (GraphRAG).

A knowledge graph complements the hybrid vector/keyword retriever: it makes the relations
between security entities explicit (subtechnique -> parent technique -> tactic; technique ->
playbook -> runbook -> incident) so the system can answer relation-dependent questions that
dense similarity alone misses, and can explain *why* a fact was retrieved.

Everything here is local and free. The core store is pure Python with no third-party
dependencies, so the test suite runs without installing anything. Optional accelerators
(``networkx`` for export, ``igraph``/``leidenalg`` or ``python-louvain`` for community
detection) are imported lazily and fall back gracefully when absent — see
``requirements-graph.txt``.
"""

from __future__ import annotations

from triage_copilot.graph.ports import GraphEdge, GraphNode, GraphStorePort
from triage_copilot.graph.store import InMemoryGraphStore

__all__ = ["GraphEdge", "GraphNode", "GraphStorePort", "InMemoryGraphStore"]
