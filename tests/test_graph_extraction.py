from triage_copilot.graph.extraction import GraphExtractor, chunk_text_for_extraction
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section


class _StubLLM:
    """Deterministic extraction stub (no Ollama)."""

    def __init__(self, payload):
        self._payload = payload
        self.calls = 0

    def generate_json(self, prompt, system=None):
        self.calls += 1
        return self._payload


def _section(doc_id, text):
    return Section(text=text, metadata={"doc_id": doc_id, "fuente": "playbook", "tecnicas": []})


_GOLDEN = {
    "entities": [
        {"name": "Brute Force", "type": "TECHNIQUE", "description": "credential guessing"},
        {"name": "lock account", "type": "RESPONSE_ACTION", "description": "containment"},
        {"name": "junk", "type": "NOT_A_TYPE", "description": "dropped"},
    ],
    "relations": [
        {"source": "Brute Force", "target": "lock account", "relation": "mitigated_by"},
    ],
}


def test_golden_chunk_produces_expected_entities():
    extractor = GraphExtractor(llm=_StubLLM(_GOLDEN))
    store = InMemoryGraphStore()
    nodes, edges = extractor.enrich_document(store, "playbook_bf", "Brute force then lock account.")
    labels = {n.label for n in store.nodes()}
    assert "Brute Force" in labels and "lock account" in labels
    assert "junk" not in labels  # invalid entity type filtered out
    assert nodes == 2 and edges == 1


def test_nodes_keep_source_doc_trace():
    extractor = GraphExtractor(llm=_StubLLM(_GOLDEN))
    store = InMemoryGraphStore()
    extractor.enrich_document(store, "playbook_bf", "text")
    ent = next(n for n in store.nodes() if n.label == "Brute Force")
    assert ent.attrs["source_doc_id"] == "playbook_bf"


def test_malformed_output_does_not_break_ingest():
    class _Bad:
        def generate_json(self, prompt, system=None):
            return {"entities": "not-a-list"}

    extractor = GraphExtractor(llm=_Bad())
    store = InMemoryGraphStore()
    nodes, edges = extractor.enrich_document(store, "d", "text")
    assert (nodes, edges) == (0, 0)  # logged + skipped, no exception


def test_chunk_size_controls_call_count():
    text = " ".join(f"w{i}" for i in range(50))
    assert len(chunk_text_for_extraction(text, 10)) == 5
    assert len(chunk_text_for_extraction(text, 1000)) == 1
    stub = _StubLLM(_GOLDEN)
    GraphExtractor(llm=stub, chunk_size=10).enrich_corpus(
        InMemoryGraphStore(), [_section("d", text)]
    )
    assert stub.calls == 5
