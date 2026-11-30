from app.eval.report_quality import (
    answer_relevance,
    extract_cited_ids,
    faithfulness,
    report_quality,
    resolve_citations,
    split_claims,
    subquestion_coverage,
)


def test_extract_cited_ids_dedupes():
    report = "A [MITRE:T1098#0] and B [runbook#2] and again [MITRE:T1098#0]."
    assert extract_cited_ids(report) == ["MITRE:T1098#0", "runbook#2"]


def test_resolve_citations_all_resolved():
    out = resolve_citations(["c1", "c2"], ["c1", "c2", "c3"])
    assert out["citation_accuracy"] == 1.0
    assert out["dangling"] == []


def test_resolve_citations_flags_dangling():
    out = resolve_citations(["c1", "ghost"], ["c1", "c2"])
    assert out["citation_accuracy"] == 0.5
    assert out["dangling"] == ["ghost"]


def test_resolve_citations_no_citations_is_perfect():
    assert resolve_citations([], ["c1"])["citation_accuracy"] == 1.0


def test_answer_relevance_overlap():
    assert answer_relevance("access key created", "An access key was created") == 1.0
    assert answer_relevance("access key created", "unrelated firewall text") == 0.0


def test_subquestion_coverage():
    report = "An access key was created and then deleted by the runbook."
    subs = ["Was an access key created?", "How was it remediated and deleted?"]
    assert subquestion_coverage(subs, report) == 1.0
    assert subquestion_coverage(["totally unrelated topic xyz"], report) == 0.0


def test_split_claims_strips_citations():
    claims = split_claims("The key was created [MITRE:T1098#0]. It was deleted later on.")
    assert all("[" not in c for c in claims)
    assert len(claims) == 2


def test_report_quality_summary():
    out = report_quality(
        "A key [c1] was created. It was deleted [c2].",
        retrieved_ids=["c1", "c2", "c3"],
        subquestions=["Was a key created?", "Was it deleted?"],
    )
    assert out["citation_accuracy"] == 1.0
    assert out["dangling_citations"] == []
    assert out["subquestion_coverage"] == 1.0


class _StubJudge:
    def __init__(self, supported):
        self._supported = supported

    def generate_json(self, prompt, system=None):
        return {"supported": self._supported}


def test_faithfulness_ratio_with_stub_judge():
    claims = ["claim a", "claim b", "claim c", "claim d"]
    assert faithfulness(claims, "evidence", _StubJudge([True, True, False, True])) == 0.75


def test_faithfulness_no_claims_is_perfect():
    assert faithfulness([], "evidence", _StubJudge([])) == 1.0
