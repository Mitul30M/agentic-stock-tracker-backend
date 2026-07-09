from __future__ import annotations

from agents import Runner, RunResultStreaming, trace

from agentic_stock_tracker.agents_def import orchestrator_agent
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
    with trace("stock-analysis"):
        result = Runner.run_streamed(
            orchestrator_agent,
            input=request.model_dump_json(),
        )

    return result