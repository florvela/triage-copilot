"""Per-request budget guardrails.

A cost-aware run caps how much an investigation may spend before it must stop, so a loop
that keeps replanning cannot run away with latency or tokens. Limits are explicit (number of
LLM calls, wall-clock ms); ``0`` means unlimited. ``exceeded`` returns the breached-limit
reason (or ``None``), which the orchestrator uses to halt the loop early.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Budget:
    max_llm_calls: int = 0  # 0 = unlimited
    max_total_ms: float = 0.0  # 0 = unlimited

    def exceeded(self, calls: int, total_ms: float) -> str | None:
        if self.max_llm_calls and calls >= self.max_llm_calls:
            return f"call budget reached ({calls}/{self.max_llm_calls})"
        if self.max_total_ms and total_ms >= self.max_total_ms:
            return f"time budget reached ({total_ms:.0f}/{self.max_total_ms:.0f} ms)"
        return None
