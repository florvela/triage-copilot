#!/usr/bin/env python
"""Concurrent load-test / profiling client for the triage pipeline.

Measures latency (P50/P95/P99), throughput and the LLM share of latency over a batch of alert
fixtures, at one concurrency level or across a sweep. By default it warm-loads the real pipeline
once and reuses it for every run (never per request); ``--synthetic MS`` swaps in a stub that
sleeps ``MS`` so the harness itself can be exercised without Ollama/models.

    python scripts/loadtest.py --concurrency 4 --total 20
    python scripts/loadtest.py --sweep 1,2,4,8 --total 8
    python scripts/loadtest.py --synthetic 150 --sweep 1,4,16 --total 32   # no models needed

See docs/LOAD_TESTING.md for how to read the output.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from app.eval.loadtest import format_report, run_load_test, sweep  # noqa: E402


def _load_alerts(directory: str) -> tuple[list[dict], list[str]]:
    base = Path(directory)
    alerts: list[dict] = []
    labels: list[str] = []
    for path in sorted(base.glob("*.json")):
        alerts.append(json.loads(path.read_text(encoding="utf-8")))
        labels.append(path.name)
    return alerts, labels


def _synthetic_handler(delay_ms: float):
    class _Result:
        def __init__(self) -> None:
            self.llm_ms = delay_ms * 0.7  # pretend ~70% of the time is the LLM
            self.llm_calls = 3
            self.execution_id = "synthetic"

    def handler(_alert: dict):
        time.sleep(delay_ms / 1000.0)
        return _Result()

    return handler


def _pipeline_handler():
    """Warm-load the real pipeline once; return handler(alert_dict) -> InvestigationResult."""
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

    def handler(alert: dict):
        validated = validate_alert(alert).model_dump()
        return investigate_alert(
            validated, store, reranker, llm, settings.pipeline, guard, audit, tools=tools
        )

    return handler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alerts", default="fixtures/alerts", help="directory of alert JSON fixtures")
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--total", type=int, default=0, help="runs to execute (0 = one per fixture)")
    parser.add_argument("--sweep", default="", help="comma-separated concurrency levels, e.g. 1,2,4,8")
    parser.add_argument("--synthetic", type=float, default=0.0, help="stub handler latency in ms (skip models)")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = parser.parse_args()

    alerts, labels = _load_alerts(args.alerts)
    if not alerts:
        parser.error(f"no alert fixtures found under {args.alerts}")

    handler = _synthetic_handler(args.synthetic) if args.synthetic > 0 else _pipeline_handler()
    total = args.total or len(alerts)

    if args.sweep:
        levels = [int(x) for x in args.sweep.split(",") if x.strip()]
        reports = sweep(handler, alerts, levels, total_per=total)
    else:
        reports = [run_load_test(handler, alerts, concurrency=args.concurrency, total=total, labels=labels)]

    if args.json:
        print(json.dumps([r.as_dict() for r in reports], indent=2))
    else:
        for report in reports:
            print(format_report(report))
        if len(reports) > 1:
            base = reports[0].latency()["p95"]
            worst = reports[-1].latency()["p95"]
            factor = (worst / base) if base else 0.0
            print(f"\ndegradation: p95 {base:.0f}ms -> {worst:.0f}ms ({factor:.1f}x) across the sweep")


if __name__ == "__main__":
    main()
