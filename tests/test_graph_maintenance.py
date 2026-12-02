from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.maintenance import GraphMaintainer
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section


def _section(doc_id, fuente, text, tecnicas):
    return Section(
        text=text,
        metadata={"doc_id": doc_id, "fuente": fuente, "tecnicas": tecnicas, "documento": doc_id},
    )


def _base():
    return [
        _section("T1078.004", "mitre", "Cloud Accounts, Initial Access.", ["T1078.004"]),
        _section("playbook_a", "playbook", "Playbook A.", ["T1078.004"]),
    ]


def test_initial_sync_adds_all():
    store = InMemoryGraphStore()
    delta = GraphMaintainer().sync(store, _base())
    assert set(delta.changed_docs) == {"T1078.004", "playbook_a"}
    assert delta.added_nodes


def test_unchanged_corpus_is_noop():
    store = InMemoryGraphStore()
    maint = GraphMaintainer()
    maint.sync(store, _base())
    delta = maint.sync(store, _base())
    assert delta.is_empty


def test_adding_document_does_not_rebuild():
    store = InMemoryGraphStore()
    maint = GraphMaintainer()
    maint.sync(store, _base())
    nodes_before = {n.id for n in store.nodes()}

    corpus = _base() + [_section("incident_x", "incident", "Incident X.", ["T1078.004"])]
    delta = maint.sync(store, corpus)

    assert delta.changed_docs == ["incident_x"]  # only the new doc re-extracted
    assert "incident_x" in {n.id for n in store.nodes()}
    assert nodes_before <= {n.id for n in store.nodes()}  # existing nodes preserved


def test_removing_document_drops_its_node():
    store = InMemoryGraphStore()
    maint = GraphMaintainer()
    maint.sync(store, _base())
    delta = maint.sync(store, [_base()[0]])  # drop playbook_a
    assert "playbook_a" in delta.removed_docs
    assert not store.has_node("playbook_a")
