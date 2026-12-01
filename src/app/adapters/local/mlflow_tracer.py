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
from contextlib import contextmanager, nullcontext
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
        # Reuse the run opened for the whole investigation (so params/metrics/artifacts land in
        # the same run as the agent spans/trace). Only start a standalone run if none is active.
        active = self._mlflow.active_run()
        run_ctx = nullcontext() if active is not None else self._mlflow.start_run()
        with run_ctx:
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


class MLflowSpanProvider:
    """Span provider that records per-agent/per-stage spans as an MLflow trace.

    Implements the :class:`triage_copilot.observability.SpanProvider` protocol using MLflow's
    fluent tracing API (``mlflow.start_span``). Spans group under one navigable trace in the local
    MLflow UI, so a single investigation shows planner/investigator/judge/remediator timings.
    """

    def __init__(self, mlflow) -> None:
        self._mlflow = mlflow

    @contextmanager
    def span(self, name: str, attributes: dict[str, Any]):
        with self._mlflow.start_span(name=name) as span:
            if attributes:
                try:
                    span.set_attributes({k: v for k, v in attributes.items()})
                except Exception:  # pragma: no cover - attribute typing is best-effort
                    span.set_attributes({k: str(v) for k, v in attributes.items()})
            yield


def build_span_provider(
    enabled: bool = True,
    tracking_uri: str = "file:./mlruns",
    experiment: str = "secops-rag-copilot",
    autolog: bool = False,
):
    """Return an :class:`MLflowSpanProvider` if MLflow is installed and enabled, else ``None``.

    Configures the local file store and experiment before any flow event (so spans attach to the
    right experiment). ``autolog`` is off by default: the generic ``mlflow.autolog`` auto-traces
    the embedding/re-ranker (torch/transformers) calls, which leaves orphaned "in progress" traces
    and forks worker processes at shutdown. We keep only the explicit per-agent spans; opt in with
    ``autolog=True`` if you want framework-level auto-tracing too.
    """
    if not enabled:
        return None
    try:
        import mlflow
    except ImportError:
        logger.info("mlflow not installed; spans disabled (install requirements-mlflow.txt to enable)")
        return None
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    if autolog:
        try:
            mlflow.autolog(log_traces=True, silent=True)
        except Exception as exc:  # pragma: no cover - autolog is best-effort
            logger.debug("mlflow.autolog unavailable: %s", exc)
    if not hasattr(mlflow, "start_span"):
        logger.info("installed mlflow lacks tracing (start_span); agent spans disabled")
        return None
    return MLflowSpanProvider(mlflow)


@contextmanager
def investigation_run(
    enabled: bool = True,
    tracking_uri: str = "file:./mlruns",
    experiment: str = "secops-rag-copilot",
    run_name: str | None = None,
):
    """Open ONE MLflow run (and a root span) for the whole investigation.

    Every per-agent span opened via the observability facade nests under this root span, so the run
    shows a single navigable trace instead of one disconnected trace per agent; the final
    params/metrics/artifacts from :func:`log_investigation` land in the same run. A no-op when
    tracing is disabled or MLflow is absent, so the caller's flow is unchanged.
    """
    if not enabled:
        yield
        return
    try:
        import mlflow
    except ImportError:
        yield
        return
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    with mlflow.start_run(run_name=run_name):
        if hasattr(mlflow, "start_span"):
            with mlflow.start_span(name="investigation"):
                yield
        else:
            yield


def flush_traces(enabled: bool = True) -> None:
    """Flush MLflow's async trace exporter so traces are persisted, not left "in progress".

    MLflow exports traces on a background thread; without this the process can exit before the
    export completes. No-op when tracing is disabled, MLflow is absent, or the API is unavailable.
    """
    if not enabled:
        return
    try:
        import mlflow
    except ImportError:
        return
    flush = getattr(mlflow, "flush_trace_async_logging", None)
    if flush is None:
        return
    try:
        flush(terminate=False)
    except Exception as exc:  # pragma: no cover - best-effort shutdown flush
        logger.debug("flush_trace_async_logging failed: %s", exc)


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
