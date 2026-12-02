from types import SimpleNamespace

from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.retriever import related_entities
from triage_copilot.investigation.models import Chunk, Section
from triage_copilot.rag.hybrid import _fused_candidates


def _chunk(cid, doc_id, tecnicas):
    return Chunk(id=cid, text=cid, metadata={"doc_id": doc_id, "fuente": "x", "tecnicas": tecnicas})


class _Index:
    def __init__(self, hits):
        self._hits = hits

    def search(self, query, k):
        return [(cid, 1.0) for cid in self._hits][:k]


class _Store:
    def __init__(self, chunks, bm25_hits, dense_hits):
        self.chunks = {c.id: c for c in chunks}
        self.bm25 = _Index(bm25_hits)
        self.dense = _Index(dense_hits)


def _graph():
    sections = [
        Section(
            text="Cloud Accounts enable Initial Access.",
            metadata={"doc_id": "T1078.004", "fuente": "mitre", "tecnicas": ["T1078.004"], "documento": "d"},
        ),
        Section(
            text="Respond to unauthorized sign-in.",
            metadata={"doc_id": "playbook_x", "fuente": "playbook", "tecnicas": ["T1078.004"], "documento": "d"},
        ),
    ]
    return build_corpus_graph(sections)


def _cfg(graph_on):
    return SimpleNamespace(
        retrieval=SimpleNamespace(top_retrieve=10, rrf_k=60),
        graph=SimpleNamespace(retrieval_enabled=graph_on, seed_from_mitre=True, hops=1, top=20),
    )


def _chunks():
    return [
        _chunk("t1_c0", "T1078.004", ["T1078.004"]),
        _chunk("pb_c0", "playbook_x", ["T1078.004"]),
    ]


def test_graph_off_is_identical_to_baseline():
    store = _Store(_chunks(), bm25_hits=["t1_c0"], dense_hits=["t1_c0"])
    # Baseline: no graph passed at all.
    baseline = _fused_candidates(store, "sign-in", _cfg(False), ["T1078.004"], None)
    # Graph store present but flag OFF -> must be identical.
    with_graph_off = _fused_candidates(
        store, "sign-in", _cfg(False), ["T1078.004"], None, graph=_graph()
    )
    assert {c.id for c in baseline} == {"t1_c0"}
    assert {c.id for c in with_graph_off} == {c.id for c in baseline}


def test_graph_on_adds_related_document():
    store = _Store(_chunks(), bm25_hits=["t1_c0"], dense_hits=["t1_c0"])
    out = _fused_candidates(store, "sign-in", _cfg(True), ["T1078.004"], None, graph=_graph())
    # The playbook chunk is only reachable through the graph relation.
    assert "pb_c0" in {c.id for c in out}


def test_related_entities_tool():
    out = related_entities(_graph(), "T1078.004")
    assert "PLAYBOOK" in out["related"]
    assert out["technique"] == "T1078.004"
