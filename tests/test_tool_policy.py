from triage_copilot.agents.remediator import ProposedAction
from triage_copilot.investigation.approval import run_with_approval
from app.adapters.local.mock_tools import build_default_registry


class FakeAudit:
    def __init__(self) -> None:
        self.events: list[tuple[str, dict]] = []

    def log(self, execution_id: str, event: str, **fields) -> dict:
        self.events.append((event, fields))
        return {}


def _run(action):
    audit = FakeAudit()
    outcomes = run_with_approval([action], build_default_registry(), audit, "exec1", approve=lambda a: True)
    return outcomes[0], audit


def test_tool_outside_allow_list_rejected_by_policy():
    outcome, audit = _run(ProposedAction(tool="rm_rf_prod", args={}))
    assert outcome.status == "rejected"
    assert outcome.result is None
    assert any(event == "action_rejected" for event, _ in audit.events)


def test_invalid_parameter_rejected_by_policy():
    action = ProposedAction(tool="block_ip", args={"ip": "1.1.1.1", "shell": "rm -rf"})
    outcome, audit = _run(action)
    assert outcome.status == "rejected"
    assert "shell" in outcome.reason
    assert any(event == "action_rejected" for event, _ in audit.events)
