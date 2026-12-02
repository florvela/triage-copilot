"""Property-based tests (code-first invariants).

Example-based tests check fixed cases; property-based tests generate many inputs and assert
invariants that must hold for all of them. This is the minimal wired-up harness (Hypothesis is
an optional dev dependency, so the module skips cleanly when it is absent) with a couple of real
invariants; it is the place to grow coverage, not a large suite.
"""

from __future__ import annotations

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import given, strategies as st  # noqa: E402

from triage_copilot.rag.fusion import reciprocal_rank_fusion  # noqa: E402
from triage_copilot.rag.metadata_filter import infer_tecnicas  # noqa: E402

_doc_ids = st.text(alphabet="abcde", min_size=1, max_size=3)
_rankings = st.lists(st.lists(_doc_ids, min_size=0, max_size=6, unique=True), min_size=1, max_size=4)


@given(rankings=_rankings)
def test_rrf_preserves_doc_set_and_orders_by_score(rankings):
    fused = reciprocal_rank_fusion(rankings, k=60)
    union = {doc for ranking in rankings for doc in ranking}
    # No document is invented or dropped.
    assert {doc for doc, _ in fused} == union
    # Scores are positive and the output is sorted descending by score.
    scores = [score for _, score in fused]
    assert all(score > 0 for score in scores)
    assert scores == sorted(scores, reverse=True)


_tech_ids = st.lists(
    st.builds(lambda n, s: f"T{n:04d}" + (f".{s:03d}" if s is not None else ""),
              st.integers(min_value=1000, max_value=9999),
              st.one_of(st.none(), st.integers(min_value=0, max_value=999))),
    min_size=0,
    max_size=5,
)


@given(ids=_tech_ids, noise=st.text(alphabet="the quick brown fox ", max_size=40))
def test_infer_tecnicas_is_deduped_subset(ids, noise):
    text = noise + " " + " ".join(ids) + " " + noise
    found = infer_tecnicas(text)
    # Order-preserving de-duplication: no repeats.
    assert len(found) == len(set(found))
    # Everything found was actually a technique id present in the text.
    assert set(found) <= set(ids) | set(infer_tecnicas(noise))
