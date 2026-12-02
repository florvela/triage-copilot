"""Profiling and load-testing core for the multi-agent pipeline.

Any optimization has to be backed by numbers, so this measures where the pipeline spends time
and how it degrades under concurrency. It is transport-agnostic: the core works over a
``handler(alert_dict) -> result`` callable (the real warm-loaded pipeline, or a synthetic stub),
runs a batch at a parametrizable concurrency, and aggregates end-to-end latency (P50/P95/P99,
reusing ``eval/metrics.py``), throughput, and the LLM share of latency — which answers the main
profiling question: is the bottleneck the LLM or retrieval/rerank. ``sweep`` repeats the batch
at increasing concurrency to surface degradation.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable

from app.eval.metrics import latency_summary

AlertHandler = Callable[[dict], Any]


@dataclass
class RunSample:
    latency_ms: float
    llm_ms: float = 0.0
    llm_calls: int = 0
    ok: bool = True
    label: str = ""
    error: str = ""


@dataclass
class LoadReport:
    concurrency: int
    total: int
    wall_ms: float
    samples: list[RunSample] = field(default_factory=list)

    @property
    def ok_samples(self) -> list[RunSample]:
        return [s for s in self.samples if s.ok]

    @property
    def errors(self) -> int:
        return sum(1 for s in self.samples if not s.ok)

    @property
    def throughput_rps(self) -> float:
        secs = self.wall_ms / 1000.0
        return (len(self.ok_samples) / secs) if secs > 0 else 0.0

    def latency(self) -> dict[str, float]:
        return latency_summary([s.latency_ms for s in self.ok_samples])

    def llm_share(self) -> float:
        """Fraction of end-to-end latency spent inside the LLM (vs retrieval/rerank/other)."""
        total = sum(s.latency_ms for s in self.ok_samples)
        llm = sum(s.llm_ms for s in self.ok_samples)
        return (llm / total) if total > 0 else 0.0

    def bottleneck(self) -> str:
        return "llm" if self.llm_share() >= 0.5 else "retrieval/other"

    def as_dict(self) -> dict[str, Any]:
        lat = self.latency()
        return {
            "concurrency": self.concurrency,
            "total": self.total,
            "ok": len(self.ok_samples),
            "errors": self.errors,
            "wall_ms": round(self.wall_ms, 1),
            "throughput_rps": round(self.throughput_rps, 3),
            "latency_ms": {k: round(v, 1) for k, v in lat.items()},
            "llm_share": round(self.llm_share(), 3),
            "bottleneck": self.bottleneck(),
        }


def _sample(handler: AlertHandler, alert: dict, label: str) -> RunSample:
    start = time.perf_counter()
    try:
        result = handler(alert)
        latency = (time.perf_counter() - start) * 1000.0
        return RunSample(
            latency_ms=latency,
            llm_ms=float(getattr(result, "llm_ms", 0.0) or 0.0),
            llm_calls=int(getattr(result, "llm_calls", 0) or 0),
            ok=True,
            label=label,
        )
    except Exception as exc:  # noqa: BLE001 - a failed run is recorded, not raised
        latency = (time.perf_counter() - start) * 1000.0
        return RunSample(latency_ms=latency, ok=False, label=label, error=f"{type(exc).__name__}: {exc}")


def run_load_test(
    handler: AlertHandler,
    alerts: list[dict],
    *,
    concurrency: int = 1,
    total: int | None = None,
    labels: list[str] | None = None,
) -> LoadReport:
    """Run ``total`` investigations (cycling through ``alerts``) at the given concurrency."""
    if not alerts:
        raise ValueError("no alerts supplied")
    total = total or len(alerts)
    tasks = [(alerts[i % len(alerts)], (labels or [""] * len(alerts))[i % len(alerts)]) for i in range(total)]
    wall_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
        samples = list(pool.map(lambda t: _sample(handler, t[0], t[1]), tasks))
    wall_ms = (time.perf_counter() - wall_start) * 1000.0
    return LoadReport(concurrency=concurrency, total=total, wall_ms=wall_ms, samples=samples)


def sweep(
    handler: AlertHandler,
    alerts: list[dict],
    concurrencies: list[int],
    *,
    total_per: int,
) -> list[LoadReport]:
    """Run the batch at each concurrency level to surface degradation (latency up / rps plateau)."""
    return [
        run_load_test(handler, alerts, concurrency=c, total=total_per) for c in concurrencies
    ]


def format_report(report: LoadReport) -> str:
    d = report.as_dict()
    lat = d["latency_ms"]
    return (
        f"concurrency={d['concurrency']:>3}  ok={d['ok']}/{d['total']} errors={d['errors']}  "
        f"rps={d['throughput_rps']:.2f}  "
        f"p50={lat['p50']:.0f}ms p95={lat['p95']:.0f}ms p99={lat['p99']:.0f}ms  "
        f"llm_share={d['llm_share']:.0%} bottleneck={d['bottleneck']}"
    )
