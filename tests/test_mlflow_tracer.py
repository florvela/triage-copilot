from dataclasses import dataclass, field

from app.adapters.local.mlflow_tracer import (
    NoOpTracer,
    agent_traces,
    build_tracer,
    log_investigation,
)
from triage_copilot.agents.judge import Decision, JudgeVerdict
from triage_copilot.investigation.models import ReActStep
from triage_copilot.investigation.ports import Tracer


@dataclass
class _Result:
    report: str = "a report"
    grounded: bool = True
    citations: list = field(default_factory=lambda: ["c1", "c2"])
    iterations: int = 1
    flagged_chunks: int = 0
    execution_id: str = "abc123"
    llm_calls: int = 4
    llm_ms: float = 120.0
    react_trace: list = field(default_factory=list)
    classification: object = None


class _RecordingTracer:
    def __init__(self):
        self.calls = []

    def log_run(self, *, params, metrics, artifacts=None, tags=None):
        self.calls.append({"params": params, "metrics": metrics, "artifacts": artifacts, "tags": tags})


def test_noop_tracer_satisfies_port_and_does_nothing():
    tracer = NoOpTracer()
    assert isinstance(tracer, Tracer)
    assert tracer.log_run(params={}, metrics={}) is None


def test_build_tracer_disabled_returns_noop():
    assert isinstance(build_tracer(enabled=False), NoOpTracer)


def test_build_tracer_without_mlflow_degrades_to_noop():
    # mlflow is not a core/test dependency, so the builder must not raise.
    tracer = build_tracer(enabled=True)
    assert isinstance(tracer, Tracer)


def test_agent_traces_from_react_steps():
    result = _Result(
        react_trace=[ReActStep(agent="planner", thought="decompose", action="plan", observation="2 subq")]
    )
    traces = agent_traces(result)
    assert traces == [{"agent": "planner", "input": "decompose", "action": "plan", "output": "2 subq"}]


def test_log_investigation_records_params_metrics_and_artifacts():
    verdict = JudgeVerdict(
        decision=Decision.likely_incident,
        confidence=0.8,
        criteria_scores={"relevance": 0.9, "coverage": 0.8, "consistency": 0.7, "source": 0.6, "grounding": 0.9},
    )
    result = _Result(classification=verdict)
    tracer = _RecordingTracer()
    log_investigation(tracer, result, params={"model": "llama3.1:8b", "top_k": 5})

    call = tracer.calls[0]
    assert call["params"]["model"] == "llama3.1:8b"
    assert call["metrics"]["llm_calls"] == 4.0
    assert call["metrics"]["judge_confidence"] == 0.8
    assert call["metrics"]["criteria_relevance"] == 0.9
    assert call["tags"]["decision"] == "likely_incident"
    assert "report.md" in call["artifacts"]
    assert "agent_trace.json" in call["artifacts"]
