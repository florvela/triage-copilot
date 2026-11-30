from triage_copilot.investigation.budget import Budget


def test_unlimited_by_default():
    assert Budget().exceeded(1000, 1_000_000) is None


def test_call_budget_breached():
    reason = Budget(max_llm_calls=5).exceeded(5, 10.0)
    assert reason is not None and "call budget" in reason


def test_time_budget_breached():
    reason = Budget(max_total_ms=1000).exceeded(2, 1500.0)
    assert reason is not None and "time budget" in reason


def test_within_budget():
    assert Budget(max_llm_calls=5, max_total_ms=1000).exceeded(3, 500.0) is None
