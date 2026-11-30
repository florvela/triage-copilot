from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section


def _section(doc_id, fuente, text, tecnicas, documento=""):
    return Section(
        text=text,
        metadata={
            "doc_id": doc_id,
            "fuente": fuente,
            "documento": documento or doc_id,
            "tecnicas": tecnicas,
            "pagina": 1,
            "seccion": "",
        },
    )


def _corpus():
    return [
        _section(
            "T1078.004",
            "mitre",
            "Cloud Accounts enable Initial Access and Persistence in cloud environments.",
            ["T1078.004"],
            "MITRE Cloud Accounts",
        ),
        _section(
            "playbook_signin",
            "playbook",
            "Respond to unauthorized console sign-in.",
            ["T1078.004"],
            "Playbook Sign-in",
        ),
        _section(
            "incident_mfa",
            "incident",
            "MFA bypass incident involving valid cloud accounts.",
            ["T1078.004"],
            "Incident MFA",
        ),
    ]


def _edges(store):
    return {(e.source, e.target, e.relation) for e in store.edges()}


def test_subtechnique_links_to_parent_and_tactic():
    store = build_corpus_graph(_corpus())
    edges = _edges(store)
    assert ("T1078.004", "T1078", "is_subtechnique_of") in edges
    assert ("T1078.004", "tactic:Initial Access", "maps_to_tactic") in edges
    assert store.get_node("T1078").type == "TECHNIQUE"
    assert store.get_node("tactic:Initial Access").type == "TACTIC"


def test_response_documents_link_to_technique():
    store = build_corpus_graph(_corpus())
    edges = _edges(store)
    assert ("T1078.004", "playbook_signin", "mitigated_by") in edges
    assert ("T1078.004", "incident_mfa", "observed_in_incident") in edges


def test_serialize_reload_roundtrip():
    store = build_corpus_graph(_corpus())
    reloaded = InMemoryGraphStore.from_json(store.to_json())
    assert {n.id for n in reloaded.nodes()} == {n.id for n in store.nodes()}
    assert _edges(reloaded) == _edges(store)


def test_build_is_idempotent():
    corpus = _corpus()
    store = build_corpus_graph(corpus)
    n1, e1 = len(store.nodes()), len(store.edges())
    build_corpus_graph(corpus, store)
    assert (len(store.nodes()), len(store.edges())) == (n1, e1)
