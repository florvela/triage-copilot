from app.adapters.local.a2a_server import JsonRpcA2AServer
from triage_copilot.investigation.a2a import AGENT_CARDS, A2ARouter
from triage_copilot.investigation.comm_guard import CommunicationError
from triage_copilot.investigation.messages import AgentMessage, Performative


class _Audit:
    def __init__(self):
        self.events = []

    def log(self, execution_id, event, **fields):
        self.events.append({"event": event, **fields})
        return {}


def _router():
    router = A2ARouter(audit=_Audit())

    def planner_handler(msg: AgentMessage) -> AgentMessage:
        return msg.reply(Performative.inform, {"subquestions": ["q1", "q2"]})

    router.register("planner", planner_handler)
    return router


def test_router_dispatches_to_destination():
    router = _router()
    req = AgentMessage(performative=Performative.request, sender="orchestrator", receiver="planner")
    resp = router.dispatch(req)
    assert resp.sender == "planner"
    assert resp.receiver == "orchestrator"
    assert resp.conversation_id == req.conversation_id


def test_router_rejects_policy_violation():
    router = _router()
    bad = AgentMessage(performative=Performative.inform, sender="investigator", receiver="remediator")
    try:
        router.dispatch(bad)
        assert False, "expected rejection"
    except CommunicationError:
        pass


def test_jsonrpc_message_send_routes():
    server = JsonRpcA2AServer(_router())
    req = AgentMessage(performative=Performative.request, sender="orchestrator", receiver="planner")
    response = server.handle(
        {"jsonrpc": "2.0", "id": 1, "method": "message/send", "params": req.model_dump(mode="json")}
    )
    assert response["result"]["performative"] == "inform"
    assert response["result"]["content"]["subquestions"] == ["q1", "q2"]


def test_jsonrpc_malformed_message_is_invalid_params():
    server = JsonRpcA2AServer(_router())
    response = server.handle(
        {"jsonrpc": "2.0", "id": 2, "method": "message/send", "params": {"performative": "nope"}}
    )
    assert response["error"]["code"] == -32602


def test_jsonrpc_policy_violation_is_error():
    server = JsonRpcA2AServer(_router())
    bad = AgentMessage(performative=Performative.inform, sender="investigator", receiver="remediator")
    response = server.handle(
        {"jsonrpc": "2.0", "id": 3, "method": "message/send", "params": bad.model_dump(mode="json")}
    )
    assert response["error"]["code"] == -32001


def test_jsonrpc_agent_card_discovery():
    server = JsonRpcA2AServer(_router())
    response = server.handle({"jsonrpc": "2.0", "id": 4, "method": "agent/cards"})
    names = {a["name"] for a in response["result"]["agents"]}
    assert names == set(AGENT_CARDS)


def test_jsonrpc_unknown_method():
    server = JsonRpcA2AServer(_router())
    response = server.handle({"jsonrpc": "2.0", "id": 5, "method": "bogus"})
    assert response["error"]["code"] == -32601
