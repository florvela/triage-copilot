"""Event-driven alert ingestion (local message-broker adapters).

SIEM alerts are naturally events, so ingestion is decoupled from the multi-agent pipeline:
alerts are consumed from an :class:`AlertEventSource`, each one drives a full
planner -> investigator -> judge -> remediator investigation, and the outcome is published
to a :class:`ResultEventSink`. The broker backend is swappable behind the ports
(``investigation/ports.py``) without touching the domain.

Two local backends keep it free and dependency-light:

* :class:`InProcBroker` -- an in-process queue (tests, embedding the consumer in a process).
* :class:`FileAlertSource` / :class:`FileResultSink` -- a file-based queue: alert JSON files are
  dropped into an inbox directory, acked by moving them to ``processed/``, and each result is
  written to an outbox directory. This reuses the event-watch cursor primitive and leaves the
  interface ready for Kafka/RabbitMQ (replace the two adapters, keep the loop).

Run the consumer against a folder queue::

    python -m app.adapters.local.event_broker --inbox queue/inbox --outbox queue/outbox --once
"""

from __future__ import annotations

import argparse
import json
import logging
import queue
import time
import uuid
from pathlib import Path
from typing import Any, Callable

from triage_copilot.investigation.ports import (
    AlertEvent,
    AlertEventSource,
    ResultEvent,
    ResultEventSink,
)

logger = logging.getLogger(__name__)

# Handler: given an alert dict, run the investigation and return a ResultEvent.
AlertHandler = Callable[[AlertEvent], ResultEvent]


class InProcBroker:
    """In-process FIFO broker implementing both ports (for tests / single-process embedding)."""

    def __init__(self) -> None:
        self._alerts: "queue.Queue[AlertEvent]" = queue.Queue()
        self.results: list[ResultEvent] = []

    # --- AlertEventSource ---
    def submit(self, alert: dict[str, Any], attributes: dict[str, Any] | None = None) -> AlertEvent:
        event = AlertEvent(id=str(uuid.uuid4()), alert=alert, attributes=attributes or {})
        self._alerts.put(event)
        return event

    def poll(self, max_messages: int = 0) -> list[AlertEvent]:
        out: list[AlertEvent] = []
        while max_messages <= 0 or len(out) < max_messages:
            try:
                out.append(self._alerts.get_nowait())
            except queue.Empty:
                break
        return out

    def ack(self, event: AlertEvent) -> None:  # nothing to retain in-proc
        return None

    # --- ResultEventSink ---
    def publish(self, result: ResultEvent) -> None:
        self.results.append(result)


class FileAlertSource:
    """File-backed ingestion queue: each ``*.json`` under ``inbox`` is one alert event.

    ``ack`` moves the processed file into ``inbox/processed/`` so a crash/restart replays only
    the un-acked alerts (at-least-once).
    """

    def __init__(self, inbox: str | Path) -> None:
        self._inbox = Path(inbox)
        self._processed = self._inbox / "processed"
        self._inbox.mkdir(parents=True, exist_ok=True)
        self._paths: dict[str, Path] = {}

    def poll(self, max_messages: int = 0) -> list[AlertEvent]:
        events: list[AlertEvent] = []
        for path in sorted(self._inbox.glob("*.json")):
            if not path.is_file():
                continue
            try:
                alert = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                logger.warning("skipping unreadable alert %s: %s", path.name, exc)
                continue
            event = AlertEvent(id=path.stem, alert=alert, attributes={"source_path": path.as_posix()})
            self._paths[event.id] = path
            events.append(event)
            if max_messages and len(events) >= max_messages:
                break
        return events

    def ack(self, event: AlertEvent) -> None:
        path = self._paths.pop(event.id, None)
        if path is None or not path.exists():
            return
        self._processed.mkdir(parents=True, exist_ok=True)
        path.replace(self._processed / path.name)


class FileResultSink:
    """Publishes each result as a JSON file under ``outbox`` (one event per investigation)."""

    def __init__(self, outbox: str | Path) -> None:
        self._outbox = Path(outbox)
        self._outbox.mkdir(parents=True, exist_ok=True)

    def publish(self, result: ResultEvent) -> None:
        record = {
            "id": result.id,
            "execution_id": result.execution_id,
            "report": result.report,
            "grounded": result.grounded,
            "citations": result.citations,
            "actions": result.actions,
            "attributes": result.attributes,
        }
        target = self._outbox / f"{result.execution_id}.json"
        target.write_text(json.dumps(record, indent=2), encoding="utf-8")


def result_event_from(event: AlertEvent, result: Any) -> ResultEvent:
    """Build a ResultEvent from an ``InvestigationResult`` (duck-typed to avoid a hard import)."""
    return ResultEvent(
        id=str(uuid.uuid4()),
        execution_id=getattr(result, "execution_id", event.id),
        report=getattr(result, "report", ""),
        grounded=bool(getattr(result, "grounded", False)),
        citations=list(getattr(result, "citations", []) or []),
        actions=[
            {"tool": a.tool, "status": a.status, "destructive": a.destructive}
            for a in getattr(result, "actions", []) or []
        ],
        attributes={"alert_id": event.alert.get("alert_id"), **event.attributes},
    )


def consume(
    source: AlertEventSource,
    sink: ResultEventSink,
    handler: AlertHandler,
    *,
    max_messages: int = 0,
    poll_interval_s: float = 2.0,
    run_once: bool = False,
) -> int:
    """Consume alerts, investigate each, publish the result; ack only after a clean publish.

    Returns the number of alerts processed. ``run_once`` drains what is available and returns;
    otherwise it loops, sleeping ``poll_interval_s`` between empty polls.
    """
    processed = 0
    while True:
        batch = source.poll(max_messages=max_messages)
        if not batch:
            if run_once:
                break
            time.sleep(poll_interval_s)
            continue
        for event in batch:
            logger.info("consuming alert event %s", event.id)
            try:
                result = handler(event)
                sink.publish(result)
                source.ack(event)
                processed += 1
            except Exception as exc:  # noqa: BLE001 - one bad alert must not stop the consumer
                logger.exception("investigation failed for alert %s: %s", event.id, exc)
        if run_once and (max_messages == 0 or processed >= max_messages):
            break
    return processed


def _build_pipeline_handler() -> AlertHandler:
    """Wire the real local pipeline (warm-loaded once) into an alert handler."""
    from app.config import get_settings
    from app.adapters.local.audit import AuditLog
    from app.adapters.local.corpus_loader import load_store
    from app.adapters.local.mock_tools import build_default_registry
    from triage_copilot.investigation.orchestrator import investigate_alert
    from triage_copilot.llm.client import build_llm
    from triage_copilot.rag.indexing import build_reranker
    from triage_copilot.validation.injection_guard import InjectionGuard
    from triage_copilot.validation.input_validation import validate_alert

    settings = get_settings()
    store = load_store(settings)
    reranker = build_reranker(settings)
    llm = build_llm(settings)
    guard = InjectionGuard(threshold=settings.pipeline.injection_guard.threshold)
    audit = AuditLog(settings.log_dir)
    tools = build_default_registry()

    def handler(event: AlertEvent) -> ResultEvent:
        alert = validate_alert(event.alert).model_dump()
        result = investigate_alert(
            alert, store, reranker, llm, settings.pipeline, guard, audit, tools=tools
        )
        return result_event_from(event, result)

    return handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Consume alerts from a file queue and investigate them.")
    parser.add_argument("--inbox", required=True, help="directory watched for incoming alert JSON files")
    parser.add_argument("--outbox", required=True, help="directory where result events are written")
    parser.add_argument("--once", action="store_true", help="drain the inbox once and exit")
    parser.add_argument("--max", type=int, default=0, help="max alerts to process (0 = unbounded)")
    parser.add_argument("--interval", type=float, default=2.0, help="seconds between empty polls")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    source = FileAlertSource(args.inbox)
    sink = FileResultSink(args.outbox)
    handler = _build_pipeline_handler()
    count = consume(
        source,
        sink,
        handler,
        max_messages=args.max,
        poll_interval_s=args.interval,
        run_once=args.once,
    )
    logger.info("processed %d alert(s)", count)


if __name__ == "__main__":
    main()
