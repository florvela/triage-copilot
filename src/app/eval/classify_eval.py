"""Alert classification metrics for the judge's triage decision.

The judge (GEN-T01/T02) classifies each alert as a likely incident, likely false
positive or inconclusive. This module scores that decision against a labelled golden
set (``alert_goldens.json``, a sidecar so the fixtures stay schema-clean) and reports a
confusion matrix, per-class precision/recall/F1, accuracy and the abstention rate.

The metric computation (``classification_metrics``) is deterministic given y_true/y_pred
and is unit-tested with synthetic data. The end-to-end runner (``main``) drives the full
LLM pipeline per fixture and is NOT part of the test suite (it needs Ollama running).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

from triage_copilot.agents.judge import Decision

LABELS: list[str] = [d.value for d in Decision]
GOLDENS_PATH = Path(__file__).with_name("alert_goldens.json")


def confusion_matrix(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str] = LABELS
) -> dict[str, dict[str, int]]:
    """Nested counts: matrix[true_label][pred_label]."""
    matrix = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        if t in matrix and p in matrix[t]:
            matrix[t][p] += 1
    return matrix


def _prf(tp: int, fp: int, fn: int) -> dict[str, float]:
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}


def classification_metrics(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str] = LABELS
) -> dict:
    """Confusion matrix + per-class P/R/F1 + accuracy + macro-F1 + abstention rate."""
    n = len(y_true)
    per_class: dict[str, dict[str, float]] = {}
    for c in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if p == c and t != c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        stats = _prf(tp, fp, fn)
        stats["support"] = sum(1 for t in y_true if t == c)
        per_class[c] = stats
    accuracy = sum(1 for t, p in zip(y_true, y_pred) if t == p) / n if n else 0.0
    macro_f1 = sum(per_class[c]["f1"] for c in labels) / len(labels) if labels else 0.0
    abstention_rate = (
        sum(1 for p in y_pred if p == Decision.inconclusive.value) / n if n else 0.0
    )
    return {
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels),
        "per_class": per_class,
        "accuracy": round(accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "abstention_rate": round(abstention_rate, 4),
        "n": n,
    }


def load_goldens() -> list[dict]:
    data = json.loads(GOLDENS_PATH.read_text(encoding="utf-8"))
    return data["goldens"]


def _print_report(report: dict) -> None:
    print(f"n={report['n']} accuracy={report['accuracy']} macro_f1={report['macro_f1']} "
          f"abstention_rate={report['abstention_rate']}")
    print("\nper-class:")
    for label, stats in report["per_class"].items():
        print(f"  {label:24} P={stats['precision']:.2f} R={stats['recall']:.2f} "
              f"F1={stats['f1']:.2f} support={stats['support']}")
    print("\nconfusion matrix (rows=true, cols=pred):")
    labels = list(report["confusion_matrix"].keys())
    print("  " + " ".join(f"{l[:12]:>13}" for l in labels))
    for t in labels:
        print(f"  {t[:12]:<13}" + " ".join(f"{report['confusion_matrix'][t][p]:>13}" for p in labels))


def main() -> None:  # pragma: no cover - end-to-end, needs a running LLM backend
    """Run the full pipeline over every labelled fixture and score the judge.

    Requires Ollama (or a configured backend) reachable; not run in the test suite.
    """
    import json as _json

    from app.adapters.local.audit import AuditLog
    from app.adapters.local.corpus_loader import load_store
    from app.config import get_settings
    from triage_copilot.investigation.orchestrator import investigate_alert
    from triage_copilot.llm.client import build_llm
    from triage_copilot.rag.indexing import build_reranker
    from triage_copilot.validation.injection_guard import InjectionGuard
    from triage_copilot.validation.input_validation import validate_alert

    fixtures_dir = Path("fixtures/alerts")
    settings = get_settings()
    store = load_store(settings)
    reranker = build_reranker(settings)
    llm = build_llm(settings)
    guard = InjectionGuard(threshold=settings.pipeline.injection_guard.threshold)
    audit = AuditLog(settings.log_dir)

    y_true: list[str] = []
    y_pred: list[str] = []
    for golden in load_goldens():
        payload = _json.loads((fixtures_dir / golden["file"]).read_text(encoding="utf-8"))
        alert = validate_alert(payload).model_dump()
        result = investigate_alert(alert, store, reranker, llm, settings.pipeline, guard, audit)
        decision = result.classification.decision.value if result.classification else "inconclusive"
        y_true.append(golden["expected_decision"])
        y_pred.append(decision)
        print(f"{golden['file']:46} expected={golden['expected_decision']:22} got={decision}")

    print("\n" + "=" * 60)
    _print_report(classification_metrics(y_true, y_pred))


if __name__ == "__main__":
    main()
