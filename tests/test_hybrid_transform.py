from triage_copilot.config import QueryTransform
from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.hybrid import _fused_candidates
from triage_copilot.rag.query_transform import QueryTransformer


def _chunk(cid):
    return Chunk(id=cid, text=cid, metadata={"doc_id": cid, "fuente": "mitre", "tecnicas": []})


class _Index:
    def __init__(self, by_query):
        self._by_query = by_query
        self.queries = []

    def search(self, query, k):
        self.queries.append(query)
        return [(cid, 1.0) for cid in self._by_query.get(query, [])][:k]


class _Store:
    def __init__(self, bm25_map, dense_map, chunk_ids):
        self.bm25 = _Index(bm25_map)
        self.dense = _Index(dense_map)
        self.chunks = {cid: _chunk(cid) for cid in chunk_ids}


class _Cfg:
    class retrieval:
        top_retrieve = 10
        rrf_k = 60


def test_no_transformer_searches_once_per_branch():
    store = _Store({"q": ["a", "b"]}, {"q": ["b", "c"]}, ["a", "b", "c"])
    out = _fused_candidates(store, "q", _Cfg, None, None, transformer=None)
    assert store.bm25.queries == ["q"]
    assert store.dense.queries == ["q"]
    assert {c.id for c in out} == {"a", "b", "c"}


def test_transformer_expands_into_extra_queries():
    store = _Store(
        {"q": ["a"], "extra": ["d"]},
        {"q": ["b"], "extra": ["d"]},
        ["a", "b", "d"],
    )

    class _LLM:
        def generate_json(self, prompt, system=None):
            return {"subqueries": ["extra"]}

    transformer = QueryTransformer(QueryTransform(decompose=True), _LLM())
    out = _fused_candidates(store, "q", _Cfg, None, None, transformer=transformer)
    assert "extra" in store.bm25.queries
    assert "d" in {c.id for c in out}
