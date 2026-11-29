from triage_copilot.investigation.monitoring import (
    REPEATED_INJECTION_THRESHOLD,
    is_anomalous_injection_rate,
)


def test_single_detection_is_not_anomalous():
    assert is_anomalous_injection_rate(1) is False


def test_repeated_detections_flagged_as_anomalous():
    assert is_anomalous_injection_rate(REPEATED_INJECTION_THRESHOLD) is True
    assert is_anomalous_injection_rate(REPEATED_INJECTION_THRESHOLD + 2) is True


def test_custom_threshold():
    assert is_anomalous_injection_rate(2, threshold=2) is True
    assert is_anomalous_injection_rate(1, threshold=2) is False
