import pytest
from pydantic import BaseModel, ValidationError

from triage_copilot.agents.judge import Verdict
from triage_copilot.agents.planner import Plan
from triage_copilot.agents.remediator import ProposedAction
from triage_copilot.investigation.models import Chunk, ReActStep, Section


def test_core_models_are_pydantic():
    for model in (Section, ReActStep, Chunk, Plan, Verdict, ProposedAction):
        assert issubclass(model, BaseModel)


def test_chunk_keeps_public_interface():
    chunk = Chunk(id="c1", text="t", metadata={"doc_id": "d1", "tecnicas": ["T1059"]})
    assert chunk.doc_id == "d1"
    assert chunk.tecnicas == ["T1059"]
    assert chunk.embedding is None
    assert chunk.model_dump()["id"] == "c1"


def test_chunk_validates_types():
    with pytest.raises(ValidationError):
        Chunk(id="c1", text="t", metadata="not-a-dict")


def test_plan_defaults_and_validation():
    plan = Plan(needs_retrieval=True, subquestions=["q1"])
    assert plan.tecnicas == []
    assert plan.remediation == []
    with pytest.raises(ValidationError):
        Plan(needs_retrieval="maybe", subquestions=[1])


def test_proposed_action_roundtrips_json():
    action = ProposedAction(tool="block_ip", args={"ip": "1.1.1.1"}, destructive=True)
    restored = ProposedAction.model_validate_json(action.model_dump_json())
    assert restored == action
