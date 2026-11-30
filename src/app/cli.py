from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path

from triage_copilot.llm.client import build_llm
from triage_copilot.investigation.orchestrator import investigate_alert
from app.config import get_settings
from app.adapters.local.approval import cli_approver
from triage_copilot.validation.injection_guard import InjectionGuard
from triage_copilot.validation.input_validation import validate_alert
from triage_copilot.rag.indexing import build_reranker
from app.adapters.local.corpus_loader import load_store
from app.logging_setup import configure_logging
from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.audit import AuditLog
from app.adapters.local.session_store import build_session_checkpointer
from app.adapters.local.mlflow_tracer import build_span_provider, build_tracer, log_investigation
from app.adapters.local.otel_tracer import build_otel_provider
from triage_copilot.observability import register_provider

logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Investigate a security alert fixture.")
    parser.add_argument("alert", help="path to an alert JSON file")
    parser.add_argument("-q", "--quiet", action="store_true", help="hide progress logs")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logs")
    parser.add_argument(
        "--session-id",
        default=None,
        help="session/thread id for short-term memory (requires session_memory.enabled)",
    )
    args = parser.parse_args()

    level = logging.WARNING if args.quiet else logging.DEBUG if args.verbose else logging.INFO
    settings = get_settings()
    configure_logging(level, settings.log_dir)

    # Register span providers before any flow event, so each agent stage is traced. Both are
    # optional and local: MLflow spans to ./mlruns (on by default), OpenTelemetry to the console
    # exporter (opt-in via OTEL_TRACING). Each degrades to a no-op when its package is absent.
    register_provider(build_span_provider(enabled=os.getenv("MLFLOW_TRACING", "1") != "0"))
    register_provider(
        build_otel_provider(enabled=os.getenv("OTEL_TRACING", "0") not in ("0", "", "false", "False"))
    )
    alert = validate_alert(json.loads(Path(args.alert).read_text(encoding="utf-8"))).model_dump()

    logger.info("loading knowledge base (embeddings index)...")
    store = load_store(settings)
    logger.info("loading cross-encoder re-ranker...")
    reranker = build_reranker(settings)
    logger.info("connecting to LLM backend (%s)...", settings.llm.backend)
    llm = build_llm(settings)
    guard = InjectionGuard(threshold=settings.pipeline.injection_guard.threshold)
    audit = AuditLog(settings.log_dir)
    tools = build_default_registry()

    # Optional session memory (default OFF in config): a checkpointer for short-term continuity
    # across the turns of one session.
    checkpointer = build_session_checkpointer(settings.pipeline.session_memory, settings.log_dir)

    def show_report(report: str, grounded: bool, reason: str) -> None:
        # Printed before any approval prompt, so the analyst decides with the report in hand.
        print("\n" + "=" * 60)
        print("INVESTIGATION REPORT\n")
        print(report)
        status = "GROUNDED" if grounded else "NOT GROUNDED — review before approving actions"
        print(f"\n[grounding: {status}]")
        if not grounded and reason:
            print(f"  reason: {reason}")
        print("\n" + "-" * 60)
        print("Proposed response actions (approve destructive ones below):")

    result = investigate_alert(
        alert,
        store,
        reranker,
        llm,
        settings.pipeline,
        guard,
        audit,
        tools=tools,
        approver=cli_approver,
        on_report=show_report,
        session_id=args.session_id,
        checkpointer=checkpointer,
    )

    print("\nCitations:")
    for citation in result.citations:
        print(" -", citation)
    if result.actions:
        print("\nResponse actions taken:")
        for action in result.actions:
            print(f" - [{action.status}] {action.tool} {action.args}")
    if result.closure:
        print("\n" + "=" * 60)
        print("CLOSURE NOTE\n")
        print(result.closure)
    print(
        f"\ngrounded={result.grounded} iterations={result.iterations} "
        f"flagged_chunks={result.flagged_chunks} execution_id={result.execution_id}"
    )

    # Record the run for offline analysis. Degrades to a no-op when MLflow is not installed
    # (optional dependency), so this never affects a plain run.
    tracer = build_tracer(enabled=os.getenv("MLFLOW_TRACING", "1") != "0")
    log_investigation(
        tracer,
        result,
        params={
            "model": settings.llm.model,
            "backend": settings.llm.backend,
            "provider": settings.llm.provider,
            "top_final": settings.pipeline.retrieval.top_final,
            "max_iterations": settings.pipeline.orchestration.max_iterations,
            "alert": Path(args.alert).name,
        },
    )


if __name__ == "__main__":
    main()
