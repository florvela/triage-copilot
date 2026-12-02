"""Span facade for per-agent/per-stage tracing.

The domain code wraps each agent stage in ``start_span(...)`` without depending on any concrete
backend. The app layer registers one or more span providers (OpenTelemetry, MLflow) at startup;
with none registered, ``start_span`` is a no-op and behaviour is unchanged. Providers that raise
are isolated so tracing never breaks an investigation.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


@runtime_checkable
class SpanProvider(Protocol):
    def span(self, name: str, attributes: dict[str, Any]): ...


_providers: list[SpanProvider] = []


def register_provider(provider: SpanProvider | None) -> None:
    if provider is not None and provider not in _providers:
        _providers.append(provider)


def clear_providers() -> None:
    _providers.clear()


@contextmanager
def start_span(name: str, **attributes: Any) -> Iterator[None]:
    """Open a span named ``name`` on every registered provider (no-op if none)."""
    if not _providers:
        yield
        return
    with ExitStack() as stack:
        for provider in _providers:
            try:
                stack.enter_context(provider.span(name, attributes))
            except Exception as exc:  # pragma: no cover - tracing must never break the run
                logger.debug("span provider %r failed to open %s: %s", provider, name, exc)
        yield
