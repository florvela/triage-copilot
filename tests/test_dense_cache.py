from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.dense_index import _fingerprint


def _chunk(cid: str, text: str) -> Chunk:
    return Chunk(id=cid, text=text, metadata={"doc_id": cid})


def test_same_corpus_same_fingerprint():
    chunks = [_chunk("a", "hello"), _chunk("b", "world")]
    assert _fingerprint("model-x", chunks) == _fingerprint("model-x", list(chunks))


def test_changed_content_invalidates_cache():
    before = [_chunk("a", "hello"), _chunk("b", "world")]
    after = [_chunk("a", "hello"), _chunk("b", "WORLD-edited")]
    assert _fingerprint("model-x", before) != _fingerprint("model-x", after)


def test_changed_embedding_model_invalidates_cache():
    chunks = [_chunk("a", "hello")]
    assert _fingerprint("model-x", chunks) != _fingerprint("model-y", chunks)
