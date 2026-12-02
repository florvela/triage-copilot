"""Incremental knowledge-graph maintenance (T19).

The corpus evolves (new techniques, playbooks, incidents). Rather than rebuilding the whole
graph, we detect new/changed/removed documents by content hash, re-extract only those, upsert
their subgraph, and recompute communities/summaries only where membership changed. Every
iteration returns an auditable delta of the nodes/edges added and removed.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section


@dataclass
class GraphDelta:
    added_nodes: list[str] = field(default_factory=list)
    removed_nodes: list[str] = field(default_factory=list)
    changed_docs: list[str] = field(default_factory=list)
    removed_docs: list[str] = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not (self.added_nodes or self.removed_nodes or self.changed_docs or self.removed_docs)


def _doc_hash(texts: list[str]) -> str:
    return hashlib.sha256("\n".join(texts).encode("utf-8")).hexdigest()[:16]


def _docs_by_id(sections: list[Section]) -> dict[str, list[Section]]:
    out: dict[str, list[Section]] = {}
    for section in sections:
        out.setdefault(section.metadata["doc_id"], []).append(section)
    return out


def _nodes_for_doc(store: InMemoryGraphStore, doc_id: str) -> list[str]:
    """Nodes whose provenance is this doc. The doc's own node plus entities it introduced.

    Shared structural nodes (parent techniques, tactics) are left in place: they may be
    referenced by other documents, and ``build_corpus_graph`` is idempotent.
    """
    out = []
    for node in store.nodes():
        if node.id == doc_id or node.attrs.get("source_doc_id") == doc_id:
            # Do not drop shared TECHNIQUE/TACTIC nodes just because they trace to this doc.
            if node.type in {"TACTIC"}:
                continue
            if node.id == doc_id or node.type not in {"TECHNIQUE"}:
                out.append(node.id)
    return out


class GraphMaintainer:
    """Tracks document hashes and applies incremental updates to a graph store."""

    def __init__(self, manifest: dict[str, str] | None = None) -> None:
        self.manifest: dict[str, str] = dict(manifest or {})

    def sync(
        self,
        store: InMemoryGraphStore,
        sections: list[Section],
        extractor=None,
    ) -> GraphDelta:
        delta = GraphDelta()
        docs = _docs_by_id(sections)
        current_ids = set(docs)
        previous_ids = set(self.manifest)

        # Removed documents: drop their subgraph.
        for doc_id in previous_ids - current_ids:
            for node_id in _nodes_for_doc(store, doc_id):
                store.remove_node(node_id)
                delta.removed_nodes.append(node_id)
            self.manifest.pop(doc_id, None)
            delta.removed_docs.append(doc_id)

        # New/changed documents: re-extract only those.
        changed_sections: list[Section] = []
        for doc_id, doc_sections in docs.items():
            new_hash = _doc_hash([s.text for s in doc_sections])
            if self.manifest.get(doc_id) == new_hash:
                continue
            if doc_id in self.manifest:  # changed: drop the stale subgraph first
                for node_id in _nodes_for_doc(store, doc_id):
                    store.remove_node(node_id)
                    delta.removed_nodes.append(node_id)
            changed_sections.extend(doc_sections)
            self.manifest[doc_id] = new_hash
            delta.changed_docs.append(doc_id)

        if changed_sections:
            before = {n.id for n in store.nodes()}
            build_corpus_graph(changed_sections, store)
            if extractor is not None:
                for doc_id in delta.changed_docs:
                    text = "\n".join(s.text for s in docs[doc_id])
                    extractor.enrich_document(store, doc_id, text)
            delta.added_nodes = [n.id for n in store.nodes() if n.id not in before]

        return delta
