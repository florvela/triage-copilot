"""Exact-match response cache over an LLM client (local prompt caching).

Identical ``(system, prompt)`` pairs within ``ttl`` seconds return the cached response
instead of re-invoking the model. Alerts of the same kind (same MITRE technique) produce
near-identical subquestions and report prompts, so this cuts latency and local compute.
``ttl <= 0`` disables caching. The clock is injectable so expiry is testable.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable


class CachingLLM:
    def __init__(self, inner, ttl: float = 0.0, now: Callable[[], float] = time.monotonic) -> None:
        self._inner = inner
        self._ttl = ttl
        self._now = now
        self._store: dict[str, tuple[float, object]] = {}
        self.hits = 0
        self.misses = 0

    @property
    def cache_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0

    def _key(self, kind: str, prompt: str, system: str | None, temperature: float) -> str:
        digest = hashlib.sha256()
        for part in (kind, system or "", prompt, str(temperature)):
            digest.update(part.encode("utf-8"))
            digest.update(b"\x00")
        return digest.hexdigest()

    def _cached(self, kind, fn, prompt, system, temperature):
        if self._ttl <= 0:
            return fn()
        key = self._key(kind, prompt, system, temperature)
        entry = self._store.get(key)
        if entry is not None and (self._now() - entry[0]) < self._ttl:
            self.hits += 1
            return entry[1]
        value = fn()
        self._store[key] = (self._now(), value)
        self.misses += 1
        return value

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        return self._cached(
            "generate",
            lambda: self._inner.generate(prompt, system=system, temperature=temperature),
            prompt,
            system,
            temperature,
        )

    def generate_json(self, prompt: str, system: str | None = None):
        return self._cached(
            "generate_json",
            lambda: self._inner.generate_json(prompt, system=system),
            prompt,
            system,
            0.0,
        )
