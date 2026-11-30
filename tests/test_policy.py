from triage_copilot.investigation.policy import decide


def test_non_destructive_auto():
    assert decide("low", destructive=False, confidence=0.1) == "auto"


def test_destructive_high_confidence_needs_human():
    assert decide("high", destructive=True, confidence=0.9) == "human"


def test_destructive_low_confidence_blocked():
    # 0.5 is below the 'low' severity threshold (0.8) -> blocked.
    assert decide("low", destructive=True, confidence=0.5) == "block"


def test_adaptive_threshold_by_severity():
    # Same confidence, different severity: allowed for critical, blocked for medium.
    assert decide("critical", destructive=True, confidence=0.35) == "human"
    assert decide("medium", destructive=True, confidence=0.35) == "block"
