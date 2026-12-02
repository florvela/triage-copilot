from triage_copilot.investigation.compression import approx_tokens, compress_evidence
from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.hybrid import ScoredChunk


def _sc(cid: str, doc_id: str, text: str, score: float) -> ScoredChunk:
    return ScoredChunk(chunk=Chunk(id=cid, text=text, metadata={"doc_id": doc_id}), score=score)


def test_dedup_by_doc_keeps_highest_score():
    scored = [
        _sc("a1", "docA", "alpha", 0.9),
        _sc("a2", "docA", "alpha copy", 0.3),
        _sc("b1", "docB", "beta", 0.5),
    ]
    out = compress_evidence(scored, token_budget=1000)
    doc_ids = [s.chunk.doc_id for s in out]
    assert doc_ids == ["docA", "docB"]  # one per doc, sorted by score
    assert out[0].score == 0.9


def test_token_budget_trims_low_scoring_chunks():
    big = "word " * 200  # ~250 tokens
    scored = [
        _sc("a", "docA", big, 0.9),
        _sc("b", "docB", big, 0.8),
        _sc("c", "docC", big, 0.1),
    ]
    out = compress_evidence(scored, token_budget=300)
    # Only the first fits the budget; at least one is always kept.
    assert len(out) == 1
    assert out[0].chunk.doc_id == "docA"


def test_citations_preserved_after_compression():
    scored = [_sc("a", "docA", "x", 0.9), _sc("b", "docB", "y", 0.8)]
    out = compress_evidence(scored, token_budget=1000)
    assert all(s.chunk.doc_id for s in out)


def test_approx_tokens_nonzero():
    assert approx_tokens("") == 1
    assert approx_tokens("a" * 40) == 10
