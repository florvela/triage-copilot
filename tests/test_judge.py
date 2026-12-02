from triage_copilot.agents.judge import Decision, Judge, JudgeVerdict, estimate_confidence


class StubLLM:
    def __init__(self, data: dict) -> None:
        self._data = data

    def generate_json(self, prompt: str, system: str | None = None):
        return self._data

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        return ""


def _verdict(data):
    return Judge(StubLLM(data)).assess("report", "context")


def test_hedged_claim_is_not_unsupported():
    # A hedged hypothesis the model wrongly flagged must be dropped -> grounded.
    data = {
        "grounded": False,
        "unsupported": ["The deletion may indicate an attempt to evade detection."],
        "reason": "x",
    }
    assert _verdict(data).grounded is True


def test_factual_unsupported_claim_fails():
    data = {"grounded": False, "unsupported": ["The account is compromised."], "reason": "x"}
    verdict = _verdict(data)
    assert verdict.grounded is False
    assert "compromised" in verdict.reason


def test_grounded_when_no_unsupported():
    assert _verdict({"grounded": True, "unsupported": [], "reason": "ok"}).grounded is True


def test_mixed_keeps_only_factual():
    data = {
        "grounded": False,
        "unsupported": [
            "This could be a brute-force attempt.",  # hedged -> dropped
            "The user is an attacker.",  # factual -> kept
        ],
        "reason": "x",
    }
    assert _verdict(data).grounded is False


def test_confidence_full_when_grounded():
    verdict = _verdict({"grounded": True, "unsupported": [], "reason": "ok"})
    assert verdict.confidence == 1.0


def test_confidence_drops_with_unsupported_facts():
    assert estimate_confidence([]) == 1.0
    assert estimate_confidence(["a", "b"]) == 0.5
    verdict = _verdict({"grounded": False, "unsupported": ["The account is compromised."], "reason": "x"})
    assert verdict.confidence < 1.0


def _classify(data):
    return Judge(StubLLM(data)).classify({"severity": "high"}, "report", "context", ["c1"])


def test_classify_returns_validated_verdict():
    data = {
        "decision": "likely_incident",
        "confidence": 0.8,
        "rationale": "strong evidence",
        "criteria_scores": {"relevance": 0.9, "coverage": 0.8, "consistency": 0.7, "source": 0.6, "grounding": 0.9},
        "citations": ["MITRE:T1098#0"],
        "missing_evidence": [],
    }
    verdict = _classify(data)
    assert isinstance(verdict, JudgeVerdict)
    assert verdict.decision is Decision.likely_incident
    assert verdict.criteria_scores["relevance"] == 0.9


def test_classify_clamps_scores_and_fills_missing_dimensions():
    verdict = _classify({"decision": "likely_false_positive", "confidence": 0.4, "criteria_scores": {"relevance": 2.0}})
    assert verdict.criteria_scores["relevance"] == 1.0  # clamped to [0, 1]
    assert verdict.criteria_scores["grounding"] == 0.0  # absent dimension defaults to 0


def test_classify_unknown_decision_falls_back_to_inconclusive():
    verdict = _classify({"decision": "banana", "confidence": 0.9})
    assert verdict.decision is Decision.inconclusive


def test_classify_uses_passed_citations_when_model_omits_them():
    verdict = _classify({"decision": "likely_incident", "confidence": 0.7})
    assert verdict.citations == ["c1"]


class _RaisingLLM:
    def generate_json(self, prompt, system=None):
        raise ValueError("bad json")

    def generate(self, prompt, system=None, temperature=0.2):
        return ""


def test_classify_abstains_on_unparseable_output():
    verdict = Judge(_RaisingLLM()).classify({"severity": "low"}, "r", "c", ["c9"])
    assert verdict.decision is Decision.inconclusive
    assert verdict.citations == ["c9"]
