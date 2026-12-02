"""OpenTelemetry span provider (local, console by default) behind the span facade.

OpenTelemetry is an OPTIONAL dependency (``requirements-otel.txt``), imported lazily; when it is
absent ``build_otel_provider`` returns ``None`` and tracing stays a no-op. By default spans print
to the console exporter, so there is no collector and no API key. A self-hosted LangFuse (or any
OTLP endpoint) can be targeted with ``OTEL_EXPORTER_OTLP_ENDPOINT`` without changing code; no keys
are required for a local, unauthenticated collector.

Registered through :func:`triage_copilot.observability.register_provider`, it emits one span per
agent stage (planner / investigator / judge / remediator) with the stage attributes attached.
"""

from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from typing import Any

logger = logging.getLogger(__name__)

_SERVICE_NAME = "secops-rag-copilot"


class OTelSpanProvider:
    """Adapts an OpenTelemetry tracer to the span facade's provider protocol."""

    def __init__(self, tracer) -> None:
        self._tracer = tracer

    @contextmanager
    def span(self, name: str, attributes: dict[str, Any]):
        with self._tracer.start_as_current_span(name) as span:
            for key, value in attributes.items():
                try:
                    span.set_attribute(key, value)
                except Exception:  # pragma: no cover - attribute typing is best-effort
                    span.set_attribute(key, str(value))
            yield


def _build_exporter():
    """Console exporter by default; OTLP (e.g. LangFuse self-hosted) when an endpoint is set."""
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if endpoint:
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

            return OTLPSpanExporter()
        except ImportError:
            logger.info("otel OTLP exporter not installed; using the console exporter instead")
    from opentelemetry.sdk.trace.export import ConsoleSpanExporter

    return ConsoleSpanExporter()


def build_otel_provider(enabled: bool = True):
    """Return an :class:`OTelSpanProvider` if OpenTelemetry is installed and enabled, else ``None``."""
    if not enabled:
        return None
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError:
        logger.info("opentelemetry not installed; tracing disabled (install requirements-otel.txt)")
        return None

    resource = Resource.create({"service.name": _SERVICE_NAME})
    provider = TracerProvider(resource=resource)
    provider.add_span_processor(BatchSpanProcessor(_build_exporter()))
    # Set the global provider once; subsequent calls reuse the existing one.
    if not isinstance(trace.get_tracer_provider(), TracerProvider):
        trace.set_tracer_provider(provider)
        active = provider
    else:
        active = trace.get_tracer_provider()
    return OTelSpanProvider(active.get_tracer(_SERVICE_NAME))
