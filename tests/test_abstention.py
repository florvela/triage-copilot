from triage_copilot.agents.judge import Decision, JudgeVerdict, finalize_decision
from triage_copilot.prompts.report import missing_evidence_section


def _verdict(decision, confidence, coverage):
    return JudgeVerdict(
        decision=decision,
        confidence=confidence,
        criteria_scores={"relevance": 0.9, "coverage": coverage, "consistency": 0.9, "source": 0.9, "grounding": 0.9},
    )


def test_confident_well_covered_verdict_is_kept():
    v = _verdict(Decision.likely_incident, confidence=0.8, coverage=0.8)
    out = finalize_decision(v, min_confidence=0.5, min_coverage=0.5)
    assert out.decision is Decision.likely_incident
    assert out.missing_evidence == []


def test_low_confidence_forces_inconclusive():
    v = _verdict(Decision.likely_incident, confidence=0.3, coverage=0.9)
    out = finalize_decision(v, min_confidence=0.5, min_coverage=0.5)
    assert out.decision is Decision.inconclusive
    assert any("confidence" in m for m in out.missing_evidence)


def test_low_coverage_forces_inconclusive():
    # Deterministic inconclusive case: high confidence but the evidence does not cover
    # the subquestions, so code abstains regardless of what the model proposed.
    v = _verdict(Decision.likely_false_positive, confidence=0.9, coverage=0.2)
    out = finalize_decision(v, min_confidence=0.5, min_coverage=0.5)
    assert out.decision is Decision.inconclusive
    assert any("coverage" in m for m in out.missing_evidence)


def test_finalize_does_not_mutate_input():
    v = _verdict(Decision.likely_incident, confidence=0.1, coverage=0.1)
    finalize_decision(v)
    assert v.decision is Decision.likely_incident
    assert v.missing_evidence == []


def test_missing_evidence_section_lists_gaps_and_next_steps():
    section = missing_evidence_section(["no corroborating incident record", "coverage below threshold"])
    assert "Evidence gaps / next steps" in section
    assert "no corroborating incident record" in section
    assert "next steps" in section.lower()


def test_missing_evidence_section_has_default_when_empty():
    assert "Insufficient evidence" in missing_evidence_section([])
