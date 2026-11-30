import pytest
from pydantic import ValidationError

from triage_copilot.investigation.messages import (
    SCHEMA_VERSION,
    AgentMessage,
    Performative,
)


def test_message_defaults_and_fields():
    msg = AgentMessage(
        performative=Performative.request,
        sender="planner",
        receiver="investigator",
        content={"query": "what happened?"},
    )
    assert msg.conversation_id
    assert msg.timestamp is not None
    assert msg.version == SCHEMA_VERSION
    assert msg.content["query"] == "what happened?"


def test_message_roundtrips_json():
    msg = AgentMessage(
        performative=Performative.inform,
        sender="investigator",
        receiver="judge",
        content={"evidence": ["c1"]},
    )
    restored = AgentMessage.model_validate_json(msg.model_dump_json())
    assert restored == msg


def test_reply_keeps_conversation_and_swaps_parties():
    req = AgentMessage(performative=Performative.request, sender="orchestrator", receiver="planner")
    rep = req.reply(Performative.inform, {"plan": "ready"})
    assert rep.conversation_id == req.conversation_id
    assert rep.sender == "planner"
    assert rep.receiver == "orchestrator"
    assert rep.performative is Performative.inform


def test_invalid_performative_and_empty_party_rejected():
    with pytest.raises(ValidationError):
        AgentMessage(performative="hack", sender="planner", receiver="judge")
    with pytest.raises(ValidationError):
        AgentMessage(performative=Performative.request, sender="", receiver="judge")
