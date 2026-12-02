from triage_copilot.investigation.halting import has_converged


def test_no_convergence_with_single_point():
    assert has_converged([0.5], min_gain=0.02) is False


def test_converged_when_gain_small():
    assert has_converged([0.80, 0.81], min_gain=0.02) is True


def test_not_converged_when_gain_large():
    assert has_converged([0.50, 0.70], min_gain=0.02) is False


def test_converged_when_score_drops():
    assert has_converged([0.70, 0.60], min_gain=0.02) is True
