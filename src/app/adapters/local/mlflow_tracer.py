"""MLflow tracing adapter (local, file-based) behind the :class:`Tracer` port.

MLflow is an OPTIONAL dependency. When it is not installed, ``build_tracer`` returns a
no-op so the system (and the test suite) runs unchanged. The adapter uses a local file
store (``file:./mlruns``), so there is no API key and no network. Install it with::

    pip install -r requirements-mlflow.txt

and inspect runs with ``mlflow ui``.
"""

from __future__ import annotations

import json
import logging
import tempfile
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class NoOpTracer:
    """Tracer that records nothing. Used when MLflow is absent or tracing is disabled."""

    enabled = False

    def log_run(
        self,
        *,
        params: dict[str, Any],
        metrics: dict[str, float],
        artifacts: dict[str, str] | None = None,
        tags: dict[str, Any] | None = None,
    ) -> None:
        return None


class MLflowTracer:
    """Logs each run to a local MLflow file store (params, metrics, artifacts)."""

    enabled = True

    def __init__(self, tracking_uri: str = "file:./mlruns", experiment: str = "secops-rag-copilot") -> None:
        import mlflow  # late import: only when MLflow is actually used

        self._mlflow = mlflow
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment(experiment)

    def log_run(
        self,
        *,
        params: dict[str, Any],
        metrics: dict[str, float],
        artifacts: dict[str, str] | None = None,
        tags: dict[str, Any] | None = None,
    ) -> None:
        with self._mlflow.start_run():
            if tags:
                self._mlflow.set_tags(tags)
            self._mlflow.log_params(params)
            self._mlflow.log_metrics({k: float(v) for k, v in metrics.items()})
            for name, content in (artifacts or {}).items():
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / name
                    path.write_text(content, encoding="utf-8")
                    self._mlflow.log_artifact(str(path))


def build_tracer(
    enabled: bool = True,
    tracking_uri: str = "file:./mlruns",
    experiment: str = "secops-rag-copilot",
):
    """Return an :class:`MLflowTracer` if MLflow is installed and enabled, else a no-op."""
    if not enabled:
        return NoOpTracer()
    try:
        return MLflowTracer(tracking_uri=tracking_uri, experiment=experiment)
    except ImportError:
        logger.info("mlflow not installed; tracing disabled (install requirements-mlflow.txt to enable)")
        return NoOpTracer()


def agent_traces(result) -> list[dict]:
    """Per-agent input/output trace, reused from the ReAct trace captured per run."""
    return [
        {"agent": step.agent, "input": step.thought, "action": step.action, "output": step.observation}
        for step in getattr(result, "react_trace", [])
    ]


def log_investigation(tracer, result, *, params: dict[str, Any]) -> None:
    """Record one investigation: params, run metrics, and artifacts (report + traces).

    ``params`` carries the configuration (model, backend, top_k, flags). Metrics reuse the
    per-run LLM metering (call count, latency) plus the judge's confidence; artifacts are
    the generated report and the agent trace table.
    """
    classification = getattr(result, "classification", None)
    metrics: dict[str, float] = {
        "llm_calls": float(getattr(result, "llm_calls", 0)),
        "llm_ms": float(getattr(result, "llm_ms", 0.0)),
        "iterations": float(getattr(result, "iterations", 0)),
        "citations": float(len(getattr(result, "citations", []))),
        "flagged_chunks": float(getattr(result, "flagged_chunks", 0)),
        "grounded": 1.0 if getattr(result, "grounded", False) else 0.0,
    }
    if classification is not None:
        metrics["judge_confidence"] = float(classification.confidence)
        for name, score in classification.criteria_scores.items():
            metrics[f"criteria_{name}"] = float(score)
    tags = {"execution_id": getattr(result, "execution_id", "")}
    if classification is not None:
        tags["decision"] = classification.decision.value
    artifacts = {
        "report.md": getattr(result, "report", ""),
        "agent_trace.json": json.dumps(agent_traces(result), indent=2),
    }
    tracer.log_run(params=params, metrics=metrics, artifacts=artifacts, tags=tags)
