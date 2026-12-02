from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

if TYPE_CHECKING:
    from triage_copilot.agents.investigator import Evidence
    from triage_copilot.investigation.sandbox import SandboxResult


@runtime_checkable
class AuditSink(Protocol):
    def log(self, execution_id: str, event: str, **fields: Any) -> dict: ...


@runtime_checkable
class DocRetriever(Protocol):
    def investigate(
        self,
        query: str,
        tecnicas: list[str] | None = None,
        fuentes: list[str] | None = None,
    ) -> "Evidence": ...


# Called with (report, grounded, grounded_reason) once the report is ready and before
# any response action runs, so a caller can present it to the analyst first.
ReportCallback = Callable[[str, bool, str], None]


@dataclass
class AlertEvent:
    """An alert pulled off the ingestion broker: the alert payload plus a broker-assigned id."""

    id: str
    alert: dict[str, Any]
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class ResultEvent:
    """The outcome of one investigation, published back as an event (report + actions taken)."""

    id: str
    execution_id: str
    report: str
    grounded: bool
    citations: list[str] = field(default_factory=list)
    actions: list[dict[str, Any]] = field(default_factory=list)
    attributes: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class AlertEventSource(Protocol):
    """Ingestion port: alerts arrive as events from a decoupled broker (file queue, Kafka, ...).

    ``poll`` returns the alerts currently available (at-least-once); the consumer calls ``ack``
    once an alert has been investigated so the same event is not replayed.
    """

    def poll(self, max_messages: int = 0) -> list[AlertEvent]: ...

    def ack(self, event: AlertEvent) -> None: ...


@runtime_checkable
class ResultEventSink(Protocol):
    """Egress port: the investigation result is published as an event for downstream systems
    (ticketing, audit, notification) without coupling them to the copilot."""

    def publish(self, result: ResultEvent) -> None: ...


@runtime_checkable
class SandboxExecutor(Protocol):
    """Port for running agent-generated calculations in isolation over already-retrieved data.

    The executor receives only the ``context`` passed to it (never the live data source) and
    returns a controlled result; isolation and resource limits are the adapter's responsibility.
    """

    def run(self, code: str, context: dict[str, Any] | None = None) -> "SandboxResult": ...


@runtime_checkable
class Tracer(Protocol):
    """Port for run-level observability (MLflow adapter, or a no-op).

    One ``log_run`` per investigation records the params that produced it, the eval
    metrics, and artifacts (the report, a metrics table, the per-agent trace). The core
    stays decoupled from any concrete tracking backend.
    """

    def log_run(
        self,
        *,
        params: dict[str, Any],
        metrics: dict[str, float],
        artifacts: dict[str, str] | None = None,
        tags: dict[str, Any] | None = None,
    ) -> None: ...
