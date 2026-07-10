from __future__ import annotations

from agents import RunConfig, Runner, RunResultStreaming

from agentic_stock_tracker.agents_def import orchestrator_agent
from agentic_stock_tracker.config import settings
from agentic_stock_tracker.schemas.api_models import AnalyzeRequest


async def run_analysis_stream(
    request: AnalyzeRequest,
) -> RunResultStreaming:
    """
    Execute the stock analysis workflow using the orchestrator agent and
    return the raw streaming result.

    The returned RunResultStreaming should be consumed by the streaming layer,
    which is responsible for translating SDK events into the frontend stream
    protocol.
    """
    tracing_config = (
        {"api_key": settings.openai_api_key}
        if settings.openai_api_key
        else None
    )

    return Runner.run_streamed(
        orchestrator_agent,
        input=request.model_dump_json(),
        run_config=RunConfig(
            workflow_name="stock-analysis",
            tracing=tracing_config,
            trace_metadata=request.model_dump(mode="json"),
        ),
    )