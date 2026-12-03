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
from app.adapters.local.corpus_loader import load_graph, load_store
from app.logging_setup import configure_logging
from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.tool_access import configured_remediation_role, filter_registry_for_role
from app.adapters.local.audit import AuditLog
from app.adapters.local.memory_store import ScratchpadMemory
from app.adapters.local.session_store import build_session_checkpointer
from triage_copilot.investigation.evolutionary_memory import EvolutionaryMemory
from app.adapters.local.mlflow_tracer import (
    build_span_provider,
    build_tracer,
    flush_traces,
    investigation_run,
    log_investigation,
)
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
    parser.add_argument(
        "--user",
        default="local-analyst",
        help="user id for per-user evolutionary memory isolation",
    )
    args = parser.parse_args()

    level = logging.WARNING if args.quiet else logging.DEBUG if args.verbose else logging.INFO
    settings = get_settings()
    configure_logging(level, settings.log_dir)

    # Register span providers before any flow event, so each agent stage is traced. Both are
    # optional and local, degrading to a no-op when their package is absent: MLflow spans/runs to
    # ./mlruns (on by default via MLFLOW_TRACING), OpenTelemetry to the console (opt-in via
    # OTEL_TRACING). The per-agent spans nest under one trace per run (see investigation_run).
    mlflow_enabled = os.getenv("MLFLOW_TRACING", "1") != "0"
    register_provider(build_span_provider(enabled=mlflow_enabled))
    register_provider(
        build_otel_provider(enabled=os.getenv("OTEL_TRACING", "0") not in ("0", "", "false", "False"))
    )
    alert = validate_alert(json.loads(Path(args.alert).read_text(encoding="utf-8"))).model_dump()

    logger.info("loading knowledge base (embeddings index)...")
    store = load_store(settings)
    logger.info("loading cross-encoder re-ranker...")
    reranker = build_reranker(settings)
    graph = None
    if settings.pipeline.graph.retrieval_enabled:
        logger.info("building knowledge graph (GraphRAG retrieval enabled)...")
        graph = load_graph()
    logger.info("connecting to LLM backend (%s)...", settings.llm.backend)
    llm = build_llm(settings)
    guard = InjectionGuard(threshold=settings.pipeline.injection_guard.threshold)
    audit = AuditLog(settings.log_dir)
    # Remediation tools: in-process registry by default. With REMEDIATION_VIA_MCP set, route
    # every tool call through the MCP server (stdio round trip); the actions stay simulated.
    mcp_bridge = None
    if os.getenv("REMEDIATION_VIA_MCP", "0") not in ("0", "", "false", "False"):
        logger.info("routing remediation tools through the MCP server (stdio)...")
        from app.adapters.local.mcp_client_tools import build_mcp_registry

        tools, mcp_bridge = build_mcp_registry()
    else:
        tools = filter_registry_for_role(build_default_registry(), configured_remediation_role())

    # Optional memory layers (both default OFF in config): a session checkpointer for short-term
    # continuity across turns, and a per-user evolutionary store for cross-investigation recall.
    checkpointer = build_session_checkpointer(settings.pipeline.session_memory, settings.log_dir)
    memory = None
    if settings.pipeline.investigation_memory.enabled:
        scratchpad = ScratchpadMemory(settings.log_dir / "investigation_memory")
        memory = EvolutionaryMemory(scratchpad, settings.pipeline.investigation_memory)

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

    # One MLflow run wraps the whole investigation: every agent span nests under its root span, and
    # the params/metrics/artifacts below land in the same run. flush_traces() forces the async trace
    # export to finish before the process exits (otherwise traces stay "in progress"). All of it
    # degrades to a no-op when MLflow is absent or MLFLOW_TRACING=0.
    tracer = build_tracer(enabled=mlflow_enabled)
    try:
        with investigation_run(enabled=mlflow_enabled, run_name=Path(args.alert).name):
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
                memory=memory,
                user_id=args.user,
                graph=graph,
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

            # Record the run for offline analysis, into the active run opened above.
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
    finally:
        # Force MLflow's async trace export to finish before the process exits.
        flush_traces(enabled=mlflow_enabled)
        if mcp_bridge is not None:
            mcp_bridge.stop()


if __name__ == "__main__":
    main()
