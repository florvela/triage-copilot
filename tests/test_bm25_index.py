from pathlib import Path

from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.bm25_index import BM25Index


def _chunks():
    return [
        Chunk(id="a", text="brute force password guessing attempts", metadata={"doc_id": "a"}),
        Chunk(id="b", text="multi factor authentication bypass", metadata={"doc_id": "b"}),
        Chunk(id="c", text="rotate compromised cloud access keys", metadata={"doc_id": "c"}),
    ]


def test_bm25_persists_and_reuse_matches_fresh(tmp_path: Path):
    chunks = _chunks()
    BM25Index(chunks, cache_dir=str(tmp_path))
    assert (tmp_path / "bm25_index.pkl").exists()

    # An index loaded from cache must rank identically to a freshly built one.
    reused = BM25Index(chunks, cache_dir=str(tmp_path))
    fresh = BM25Index(chunks, cache_dir=None)
    assert reused.search("rotate access keys", 3) == fresh.search("rotate access keys", 3)


def test_bm25_rebuilds_when_corpus_changes(tmp_path: Path):
    BM25Index(_chunks(), cache_dir=str(tmp_path))
    changed = _chunks() + [Chunk(id="d", text="isolate the host", metadata={"doc_id": "d"})]
    index = BM25Index(changed, cache_dir=str(tmp_path))
    assert {doc for doc, _ in index.search("isolate host", 4)} == {"a", "b", "c", "d"}
