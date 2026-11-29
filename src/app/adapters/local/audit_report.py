"""Consultable audit report over the uniform JSONL event stream (GOVERN accountability).

The audit sink writes one JSON object per line with a shared shape (``ts``, ``execution_id``,
``event``, plus fields). This reads that stream back and summarizes it for an accountability
report: how many runs, which security-relevant events fired, and a per-run breakdown.

    python -m app.adapters.local.audit_report [LOG_DIR]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

# Events that matter for an accountability report, grouped by category.
_CATEGORIES = {
    "access": {"plan_created", "evidence_selected"},
    "guardrail": {"injection_suspected", "grounding_failed", "anomaly_detected"},
    "approval": {"action_pending_approval", "action_declined"},
    "action": {"action_executed", "action_rejected"},
}


def read_events(log_dir: str | Path) -> list[dict[str, Any]]:
    path = Path(log_dir) / "security.jsonl"
    if not path.exists():
        return []
    events: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            events.append(json.loads(line))
    return events


def summarize(log_dir: str | Path) -> dict[str, Any]:
    events = read_events(log_dir)
    by_event = Counter(e.get("event") for e in events)
    runs = sorted({e.get("execution_id") for e in events if e.get("execution_id")})
    categories = {
        name: sum(by_event[event] for event in names) for name, names in _CATEGORIES.items()
    }
    return {
        "runs": len(runs),
        "total_events": len(events),
        "by_event": dict(by_event),
        "by_category": categories,
    }


def main() -> None:
    log_dir = sys.argv[1] if len(sys.argv) > 1 else "logs"
    report = summarize(log_dir)
    print(f"runs: {report['runs']}  total_events: {report['total_events']}")
    print("by category:")
    for name, count in report["by_category"].items():
        print(f"  {name:10} {count}")
    print("by event:")
    for name, count in sorted(report["by_event"].items()):
        print(f"  {name:24} {count}")


if __name__ == "__main__":
    main()
