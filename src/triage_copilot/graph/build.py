"""Build the knowledge graph from the security corpus front-matter and MITRE ids.

Nodes are security entities (MITRE techniques and tactics, playbooks, runbooks, incidents)
and edges are typed relations derived structurally from the corpus:

- ``is_subtechnique_of`` — T1078.004 -> T1078, read from the dotted MITRE id.
- ``maps_to_tactic``     — technique -> tactic, read from the technique prose.
- ``mitigated_by``       — technique -> playbook, from a playbook's ``tecnicas`` front-matter.
- ``responded_with``     — technique -> runbook,  from a runbook's ``tecnicas`` front-matter.
- ``observed_in_incident`` — technique -> incident, from an incident's ``tecnicas`` front-matter.

This stage needs no LLM: it is deterministic and reproducible. LLM-based entity/relation
extraction that enriches the graph lives in ``graph.extraction`` (T02).
"""

from __future__ import annotations

from triage_copilot.graph.ports import GraphEdge, GraphNode
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section

# MITRE ATT&CK Enterprise tactics, matched case-insensitively against technique prose.
MITRE_TACTICS = [
    "Reconnaissance",
    "Resource Development",
    "Initial Access",
    "Execution",
    "Persistence",
    "Privilege Escalation",
    "Defense Evasion",
    "Credential Access",
    "Discovery",
    "Lateral Movement",
    "Collection",
    "Command and Control",
    "Exfiltration",
    "Impact",
]

# How a document's ``fuente`` maps to (node type, relation used to link its techniques).
_SOURCE_KINDS = {
    "mitre": ("TECHNIQUE", None),
    "playbook": ("PLAYBOOK", "mitigated_by"),
    "runbook": ("RUNBOOK", "responded_with"),
    "incident": ("INCIDENT", "observed_in_incident"),
}


def _parent_technique(technique_id: str) -> str | None:
    """Parent of a dotted MITRE id, e.g. ``T1078.004`` -> ``T1078``; ``None`` otherwise."""
    if "." in technique_id:
        return technique_id.rsplit(".", 1)[0]
    return None


def _kind_for(fuente: str, doc_id: str) -> tuple[str, str | None]:
    if fuente in _SOURCE_KINDS:
        return _SOURCE_KINDS[fuente]
    # Fallback heuristics when ``fuente`` is blank (older corpus files).
    stem = doc_id.lower()
    if doc_id[:1] in {"T", "t"} and doc_id[1:2].isdigit():
        return ("TECHNIQUE", None)
    if "incident" in stem:
        return ("INCIDENT", "observed_in_incident")
    if "runbook" in stem:
        return ("RUNBOOK", "responded_with")
    if "playbook" in stem:
        return ("PLAYBOOK", "mitigated_by")
    return ("DOCUMENT", "mitigated_by")


def _docs_from_sections(sections: list[Section]) -> dict[str, dict]:
    """Aggregate sections into one record per ``doc_id``."""
    docs: dict[str, dict] = {}
    for section in sections:
        meta = section.metadata
        doc_id = meta["doc_id"]
        record = docs.setdefault(
            doc_id,
            {
                "doc_id": doc_id,
                "fuente": meta.get("fuente", ""),
                "documento": meta.get("documento", doc_id),
                "tecnicas": list(meta.get("tecnicas", []) or []),
                "text": [],
            },
        )
        record["text"].append(section.text)
        for technique in meta.get("tecnicas", []) or []:
            if technique not in record["tecnicas"]:
                record["tecnicas"].append(technique)
    for record in docs.values():
        record["text"] = "\n".join(record["text"])
    return docs


def _tactics_in(text: str) -> list[str]:
    lowered = text.lower()
    return [tactic for tactic in MITRE_TACTICS if tactic.lower() in lowered]


def _technique_node(doc_id: str, label: str, source_doc: str) -> GraphNode:
    return GraphNode(id=doc_id, type="TECHNIQUE", label=label, attrs={"source_doc_id": source_doc})


def build_corpus_graph(
    sections: list[Section], store: InMemoryGraphStore | None = None
) -> InMemoryGraphStore:
    """Populate a graph store from parsed corpus sections. Idempotent (safe to re-run)."""
    store = store or InMemoryGraphStore()
    docs = _docs_from_sections(sections)

    for record in docs.values():
        doc_id = record["doc_id"]
        node_type, link_relation = _kind_for(record["fuente"], doc_id)
        store.upsert_node(
            GraphNode(
                id=doc_id,
                type=node_type,
                label=record["documento"],
                attrs={"source_doc_id": doc_id, "fuente": record["fuente"]},
            )
        )

        if node_type == "TECHNIQUE":
            _add_technique_structure(store, doc_id, record)
            continue

        # Response/evidence documents link to each technique they reference.
        for technique in record["tecnicas"]:
            if not store.has_node(technique):
                store.upsert_node(_technique_node(technique, technique, technique))
                _add_technique_hierarchy(store, technique)
            store.upsert_edge(
                GraphEdge(source=technique, target=doc_id, relation=link_relation or "related_to")
            )

    return store


def _add_technique_structure(store: InMemoryGraphStore, doc_id: str, record: dict) -> None:
    # The node id is the file stem; the canonical technique id(s) are in ``tecnicas``.
    technique_ids = record["tecnicas"] or [doc_id]
    for technique in technique_ids:
        if technique != doc_id:
            store.upsert_node(_technique_node(technique, technique, doc_id))
            store.upsert_edge(
                GraphEdge(source=doc_id, target=technique, relation="describes_technique")
            )
        _add_technique_hierarchy(store, technique)
        for tactic in _tactics_in(record["text"]):
            tactic_id = f"tactic:{tactic}"
            store.upsert_node(GraphNode(id=tactic_id, type="TACTIC", label=tactic))
            store.upsert_edge(
                GraphEdge(source=technique, target=tactic_id, relation="maps_to_tactic")
            )


def _add_technique_hierarchy(store: InMemoryGraphStore, technique_id: str) -> None:
    parent = _parent_technique(technique_id)
    if parent is None:
        return
    if not store.has_node(parent):
        store.upsert_node(_technique_node(parent, parent, parent))
    store.upsert_edge(
        GraphEdge(source=technique_id, target=parent, relation="is_subtechnique_of")
    )
