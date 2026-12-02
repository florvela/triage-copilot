from triage_copilot.agents.remediator import ProposedAction
from triage_copilot.investigation.approval import run_with_approval
from triage_copilot.investigation.models import ReActStep
from triage_copilot.investigation.orchestrator import _investigator_step, _remediator_steps
from app.adapters.local.mock_tools import build_default_registry


class FakeAudit:
    def log(self, execution_id, event, **fields):
        return {}


def test_investigator_step_structure():
    step = _investigator_step("what happened?", ["T1110"], 3, 0.42)
    assert isinstance(step, ReActStep)
    assert step.agent == "investigator"
    assert step.thought == "what happened?"
    assert "T1110" in step.action
    assert "3 chunks" in step.observation


def test_remediator_steps_capture_disposition():
    action = ProposedAction(tool="block_ip", args={"ip": "1.1.1.1"}, destructive=True, reason="malicious IP")
    outcomes = run_with_approval([action], build_default_registry(), FakeAudit(), "exec1", approve=None)
    steps = _remediator_steps(outcomes)
    assert len(steps) == 1
    assert steps[0].agent == "remediator"
    assert steps[0].thought == "malicious IP"
    assert "block_ip" in steps[0].action
    assert steps[0].observation == "status=pending_approval"
