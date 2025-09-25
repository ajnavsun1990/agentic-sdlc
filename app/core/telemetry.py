"""
Module: app.core.telemetry

Purpose
  Initialize OpenTelemetry tracing/metrics providers when available.
  No-ops gracefully if OTel libraries are not present.

Exposed API
  - init_otel(service_name: str = 'agentic-sdlc') -> None
"""
from typing import Optional

try:
    from opentelemetry import trace, metrics  # type: ignore
    from opentelemetry.sdk.resources import Resource  # type: ignore
    from opentelemetry.sdk.trace import TracerProvider  # type: ignore
    from opentelemetry.sdk.metrics import MeterProvider  # type: ignore
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter  # type: ignore
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter  # type: ignore
except Exception:  # pragma: no cover
    trace = metrics = Resource = TracerProvider = MeterProvider = None
    BatchSpanProcessor = ConsoleSpanExporter = OTLPSpanExporter = None


def init_otel(service_name: str = 'agentic-sdlc') -> None:
    """Initialize OpenTelemetry tracer/meter providers if available.

    Args:
        service_name: Logical service name attached to resources.

    Notes:
        - Adds ConsoleSpanExporter by default, and OTLPSpanExporter when
          the environment/config permits.
        - Silently no-ops if required OTel packages are missing.
    """
    if not trace or not metrics:
        return
    resource = Resource.create({"service.name": service_name})
    tp = TracerProvider(resource=resource)
    tp.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    try:
        tp.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    except Exception:
        pass
    trace.set_tracer_provider(tp)
    mp = MeterProvider(resource=resource)
    metrics.set_meter_provider(mp)
