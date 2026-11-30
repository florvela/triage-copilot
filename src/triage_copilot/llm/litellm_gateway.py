"""LiteLLM gateway: a single policy layer over the LiteLLM backend.

Extends the plain LiteLLM adapter (T02) with the controls an AI gateway provides, kept local
and dependency-light:

* **Virtual keys / budgets** - each key carries a per-process :class:`Budget` (call/time caps,
  reused from :mod:`triage_copilot.investigation.budget`) plus a token cap.
* **Rate limiting** - a sliding-window cap on requests per key.
* **Fallbacks** - an ordered model chain; a model that raises :class:`LLMUnavailable` falls
  through to the next.
* **MCP gateway hook** - an optional tool allow-list per key, applied to a tool registry so the
  agent only sees the tools the key is permitted to call.

Everything defaults off: with no gateway config the system uses the direct backends unchanged.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field

from triage_copilot.investigation.budget import Budget
from triage_copilot.llm.client import LLMUnavailable
from triage_copilot.llm.litellm_client import LiteLLMClient

logger = logging.getLogger(__name__)


class RateLimiter:
    """Sliding-window request rate limiter. ``limit <= 0`` disables it."""

    def __init__(self, limit: int, window_s: float = 60.0, now: Callable[[], float] = time.monotonic) -> None:
        self._limit = limit
        self._window = window_s
        self._now = now
        self._events: deque[float] = deque()

    def check(self) -> bool:
        if self._limit <= 0:
            return True
        now = self._now()
        while self._events and (now - self._events[0]) >= self._window:
            self._events.popleft()
        if len(self._events) >= self._limit:
            return False
        self._events.append(now)
        return True


@dataclass
class VirtualKey:
    """An application/team key: what it may spend and which models/tools it may reach."""

    name: str
    models: list[str]  # ordered fallback chain; first is primary
    budget: Budget = field(default_factory=Budget)
    max_tokens: int = 0  # 0 = unlimited (rough estimate, prompt+completion)
    rate_limit: int = 0
    rate_window: float = 60.0
    allowed_tools: set[str] | None = None  # None = all tools permitted


@dataclass
class _Usage:
    calls: int = 0
    total_ms: float = 0.0
    est_tokens: int = 0


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class GatewayError(LLMUnavailable):
    """Raised when a virtual key exceeds its budget or rate limit."""


class LiteLLMGateway:
    """LLM client that enforces a virtual key's policy, then routes via LiteLLM with fallbacks."""

    def __init__(
        self,
        key: VirtualKey,
        base_url: str,
        *,
        gateway_url: str | None = None,
        now: Callable[[], float] = time.monotonic,
    ) -> None:
        self._key = key
        self._base_url = base_url
        self._gateway_url = gateway_url
        self._usage = _Usage()
        self._limiter = RateLimiter(key.rate_limit, key.rate_window, now=now)
        self._now = now
        self._clients: dict[str, LiteLLMClient] = {}

    @property
    def allowed_tools(self) -> set[str] | None:
        return self._key.allowed_tools

    def _client(self, model: str) -> LiteLLMClient:
        client = self._clients.get(model)
        if client is None:
            client = LiteLLMClient(
                self._base_url,
                model,
                gateway_url=self._gateway_url,
                api_key=self._key.name,
            )
            self._clients[model] = client
        return client

    def _enforce(self, prompt: str, system: str | None) -> None:
        reason = self._key.budget.exceeded(self._usage.calls, self._usage.total_ms)
        if reason is not None:
            raise GatewayError(f"virtual key '{self._key.name}' {reason}")
        est = _estimate_tokens(prompt) + _estimate_tokens(system or "")
        if self._key.max_tokens and (self._usage.est_tokens + est) > self._key.max_tokens:
            raise GatewayError(
                f"virtual key '{self._key.name}' token budget reached "
                f"({self._usage.est_tokens}/{self._key.max_tokens})"
            )
        if not self._limiter.check():
            raise GatewayError(
                f"virtual key '{self._key.name}' rate limit reached "
                f"({self._key.rate_limit}/{self._key.rate_window:.0f}s)"
            )

    def _route(self, op: Callable[[LiteLLMClient], object], prompt: str, system: str | None):
        self._enforce(prompt, system)
        start = self._now()
        errors: list[str] = []
        for model in self._key.models:
            try:
                result = op(self._client(model))
            except LLMUnavailable as exc:
                errors.append(f"{model}: {exc}")
                logger.warning("gateway fallback: model %s failed (%s)", model, exc)
                continue
            self._usage.calls += 1
            self._usage.total_ms += (self._now() - start) * 1000.0
            self._usage.est_tokens += _estimate_tokens(prompt) + _estimate_tokens(system or "")
            return result
        raise LLMUnavailable(
            f"all gateway models failed for key '{self._key.name}' -> " + " | ".join(errors)
        )

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        return self._route(
            lambda c: c.generate(prompt, system=system, temperature=temperature), prompt, system
        )

    def generate_json(self, prompt: str, system: str | None = None):
        return self._route(lambda c: c.generate_json(prompt, system=system), prompt, system)


def apply_mcp_allowlist(registry, allowed: set[str] | None):
    """MCP gateway hook: return a registry exposing only the tools the key is permitted to call.

    ``allowed=None`` returns the registry unchanged (every tool permitted). This is how a virtual
    key limits the tool catalogue the remediator's function-calling can reach.
    """
    if allowed is None:
        return registry
    from triage_copilot.investigation.tools import ToolRegistry

    filtered = ToolRegistry()
    for tool in registry.all():
        if tool.name in allowed:
            filtered.register(tool)
    return filtered


def build_gateway(settings, role: str | None = None, default_model: str | None = None):
    """Build a :class:`LiteLLMGateway` from ``settings.llm`` gateway fields, or ``None`` if off."""
    llm = settings.llm
    if not getattr(llm, "gateway_enabled", False):
        return None
    models = list(getattr(llm, "gateway_models", []) or [])
    primary = default_model or llm.model
    if primary not in models:
        models = [primary, *models]
    key = VirtualKey(
        name=getattr(llm, "gateway_key", None) or "secops-copilot",
        models=models,
        budget=Budget(
            max_llm_calls=int(getattr(llm, "gateway_max_calls", 0) or 0),
            max_total_ms=float(getattr(llm, "gateway_max_ms", 0.0) or 0.0),
        ),
        max_tokens=int(getattr(llm, "gateway_max_tokens", 0) or 0),
        rate_limit=int(getattr(llm, "gateway_rate_limit", 0) or 0),
        rate_window=float(getattr(llm, "gateway_rate_window", 60.0) or 60.0),
        allowed_tools=getattr(llm, "gateway_allowed_tools", None),
    )
    return LiteLLMGateway(key, llm.base_url, gateway_url=getattr(llm, "gateway_url", None))
