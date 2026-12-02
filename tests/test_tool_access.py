from triage_copilot.agents.remediator import ProposedAction
from triage_copilot.investigation.approval import run_with_approval
from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.tool_access import filter_registry_for_role


class FakeAudit:
    def __init__(self):
        self.events = []

    def log(self, execution_id, event, **fields):
        self.events.append((event, fields))
        return {}


def test_analyst_registry_excludes_destructive_tools():
    registry = filter_registry_for_role(build_default_registry(), "analyst")
    names = set(registry.names())
    assert names == {"create_ticket", "notify"}
    assert registry.get("block_ip") is None


def test_unknown_role_gets_no_tools():
    registry = filter_registry_for_role(build_default_registry(), "intruder")
    assert registry.names() == []


def test_injection_cannot_elevate_privilege_for_analyst():
    # Even if the model is tricked into proposing a destructive action, an analyst's registry does
    # not contain it, so the deterministic policy gate rejects it — enforcement is outside the LLM.
    registry = filter_registry_for_role(build_default_registry(), "analyst")
    audit = FakeAudit()
    action = ProposedAction(tool="block_ip", args={"ip": "1.1.1.1"}, destructive=True)
    outcomes = run_with_approval([action], registry, audit, "exec1", approve=lambda a: True)
    assert outcomes[0].status == "rejected"
    assert any(event == "action_rejected" for event, _ in audit.events)


def test_responder_can_reach_destructive_tools():
    registry = filter_registry_for_role(build_default_registry(), "responder")
    assert registry.get("block_ip") is not None
