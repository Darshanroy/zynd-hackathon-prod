from openinference.instrumentation.langchain import LangChainInstrumentor
from opentelemetry import trace as otel_trace
from opentelemetry.sdk import trace as sdk_trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
import os
from src.utils.logger import setup_logger

logger = setup_logger("Observability")

def init_observability(project_name="JanSahayak-MAS"):
    """
    Initializes OTel tracing for MAS observability using custom logging.
    """
    try:
        # 1. Setup OTel Tracer Provider
        resource = Resource(attributes={"service.name": project_name})
        tracer_provider = sdk_trace.TracerProvider(resource=resource)
        otel_trace.set_tracer_provider(tracer_provider)

        # 2. Add Console Span Processor (Zero-dependency logging)
        # This will log traces to the standard output in a structured way.
        console_exporter = ConsoleSpanExporter()
        tracer_provider.add_span_processor(SimpleSpanProcessor(console_exporter))

        # 3. Instrument LangChain
        LangChainInstrumentor().instrument()
        
        logger.info(f"OTel Tracing active via Console/Logs. Service: {project_name}")
    except Exception as e:
        logger.warning(f"Failed to initialize OTel: {e}. Performance tracing disabled.")
    
    return None # Return None as we are no longer using the Phoenix session
