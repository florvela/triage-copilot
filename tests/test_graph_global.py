from triage_copilot.graph.global_answer import global_answer
from triage_copilot.graph.summaries import CommunitySummary


class _StubLLM:
    """Maps community 0 -> score 90, community 1 -> score 0 (discarded)."""

    def generate_json(self, prompt, system=None):
        if "C0" in prompt:
            return {"answer": "useful partial", "score": 90}
        return {"answer": "noise", "score": 0}

    def generate(self, prompt, system=None, temperature=0.2):
        return "final synthesized answer"


def _summaries():
    return {
        0: CommunitySummary(community_id=0, level=0, text="C0 details", node_hash="h0"),
        1: CommunitySummary(community_id=1, level=0, text="C1 details", node_hash="h1"),
    }


def test_zero_score_partials_discarded():
    result = global_answer("q", _summaries(), _StubLLM())
    kept = {p.community_id for p in result.partials}
    assert kept == {0}  # community 1 scored 0, dropped
    assert result.scores == {0: 90, 1: 0}  # all scores recorded
    assert result.answer == "final synthesized answer"


def test_empty_when_all_zero():
    class _AllZero:
        def generate_json(self, prompt, system=None):
            return {"answer": "x", "score": 0}

        def generate(self, prompt, system=None, temperature=0.2):
            return "unused"

    result = global_answer("q", _summaries(), _AllZero())
    assert result.answer == "" and result.partials == []
