"""Per-run LLM instrumentation: count calls and accumulate latency.

Each LLM call is the dominant latency and the main source of context-handling error, so the
orchestrator wraps the shared client in a ``MeteredLLM`` to count how many calls an alert takes
and how long they cost. Token counts are backend-dependent (the native Ollama backend does not
expose them uniformly), so only call count and wall-clock latency are tracked here.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class CallStats:
    calls: int = 0
    total_ms: float = 0.0
    # Per-call latencies (ms), overall and grouped by pipeline stage, so a run can be
    # summarised with percentiles (P50/P95/P99) and the slowest stage identified.
    durations: list[float] = field(default_factory=list)
    by_stage: dict[str, list[float]] = field(default_factory=dict)


class MeteredLLM:
    def __init__(self, inner) -> None:
        self._inner = inner
        self.stats = CallStats()

    def _timed(self, fn, *args, stage: str | None = None, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed = (time.perf_counter() - start) * 1000.0
            self.stats.calls += 1
            self.stats.total_ms += elapsed
            self.stats.durations.append(elapsed)
            if stage:
                self.stats.by_stage.setdefault(stage, []).append(elapsed)

    def generate(
        self, prompt: str, system: str | None = None, temperature: float = 0.2, stage: str | None = None
    ) -> str:
        return self._timed(
            self._inner.generate, prompt, system=system, temperature=temperature, stage=stage
        )

    def generate_json(self, prompt: str, system: str | None = None, stage: str | None = None):
        return self._timed(self._inner.generate_json, prompt, system=system, stage=stage)
