from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from agentic_stock_tracker.core.runner import run_analysis_stream
from agentic_stock_tracker.schemas.api_models import AnalyzeRequest
from agentic_stock_tracker.streaming.event_stream import stream_agent_events
from agentic_stock_tracker.streaming.vercel_ai import to_vercel_ai_stream

router = APIRouter(prefix="/api", tags=["Analysis"])


@router.post("/analyze")
async def analyze(request: AnalyzeRequest) -> StreamingResponse:
    """
    Stream a complete stock analysis workflow.
    """

    try:
        run_result = await run_analysis_stream(request)

        stream = to_vercel_ai_stream(
            stream_agent_events(run_result)
        )

        return StreamingResponse(
            stream,
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc