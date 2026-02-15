import time
from typing import Optional, Dict, Any
from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from app.config import get_settings

settings = get_settings()


class TracingContext:
    """Simple tracing context without external dependencies"""
    
    def __init__(self, trace_id: Optional[str] = None, span_id: Optional[str] = None):
        self.trace_id = trace_id or self._generate_id()
        self.span_id = span_id or self._generate_id()
        self.start_time = time.time()
        self.spans: Dict[str, Any] = {}
    
    @staticmethod
    def _generate_id() -> str:
        import uuid
        return str(uuid.uuid4())
    
    def create_span(self, name: str, attributes: Optional[Dict] = None):
        """Create a trace span"""
        span = {
            "name": name,
            "span_id": self._generate_id(),
            "start_time": time.time(),
            "attributes": attributes or {},
        }
        self.spans[name] = span
        return span
    
    def end_span(self, name: str):
        """End a trace span"""
        if name in self.spans:
            self.spans[name]["end_time"] = time.time()
            self.spans[name]["duration_ms"] = (
                self.spans[name]["end_time"] - self.spans[name]["start_time"]
            ) * 1000
    
    def get_trace_data(self) -> Dict:
        """Get complete trace data"""
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "total_duration_ms": (time.time() - self.start_time) * 1000,
            "spans": self.spans,
        }


def setup_observability():
    """Setup OpenTelemetry instrumentation"""
    if settings.JAEGER_ENABLED:
        jaeger_exporter = JaegerExporter(
            agent_host_name=settings.JAEGER_HOST,
            agent_port=settings.JAEGER_PORT,
        )
        trace.set_tracer_provider(TracerProvider())
        trace.get_tracer_provider().add_span_processor(
            BatchSpanProcessor(jaeger_exporter)
        )
