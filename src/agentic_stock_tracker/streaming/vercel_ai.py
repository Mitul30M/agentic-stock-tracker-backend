from __future__ import annotations

import json
from collections.abc import AsyncIterator

from agentic_stock_tracker.streaming.events import (
    AgentCompletedEvent,
    AgentHandoffEvent,
    AgentStartedEvent,
    DoneEvent,
    ErrorEvent,
    FinalOutputEvent,
    StatusEvent,
    StreamEvent,
    TextDeltaEvent,
    ToolCallEvent,
    ToolResultEvent,
)


def _sse(event: str, data: dict) -> str:
    """
    Build a Server-Sent Event (SSE).

    The frontend can consume these events directly while remaining compatible
    with AI SDK 5's transport layer.
    """
    return (
        f"event: {event}\n"
        f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
    )


async def to_vercel_ai_stream(
    events: AsyncIterator[StreamEvent],
) -> AsyncIterator[str]:
    """
    Serialize internal StreamEvents into SSE messages for the frontend.

    Every event has:
        event: <event-name>
        data: <json-payload>

    This keeps the OpenAI SDK completely isolated from the frontend protocol.
    """

    async for event in events:

        # Status
        if isinstance(event, StatusEvent):
            yield _sse(
                "status",
                {
                    "message": event.message,
                },
            )
            continue

        # Agent lifecycle
        if isinstance(event, AgentStartedEvent):
            yield _sse(
                "agent_started",
                {
                    "agent": event.agent,
                },
            )
            continue

        if isinstance(event, AgentCompletedEvent):
            yield _sse(
                "agent_completed",
                {
                    "agent": event.agent,
                },
            )
            continue

        if isinstance(event, AgentHandoffEvent):
            yield _sse(
                "agent_handoff",
                {
                    "from": event.from_agent,
                    "to": event.to_agent,
                },
            )
            continue

        # Tool execution
        if isinstance(event, ToolCallEvent):
            yield _sse(
                "tool_call",
                {
                    "agent": event.agent,
                    "tool": event.tool,
                    "arguments": event.arguments,
                },
            )
            continue

        if isinstance(event, ToolResultEvent):
            yield _sse(
                "tool_result",
                {
                    "agent": event.agent,
                    "tool": event.tool,
                },
            )
            continue

        # Streaming text
        if isinstance(event, TextDeltaEvent):
            yield _sse(
                "text_delta",
                {
                    "agent": event.agent,
                    "delta": event.delta,
                },
            )
            continue

        # Final output
        if isinstance(event, FinalOutputEvent):
            payload = (
                event.output.model_dump(mode="json")
                if hasattr(event.output, "model_dump")
                else event.output
            )

            yield _sse(
                "final_output",
                payload,
            )
            continue

        # Errors
        if isinstance(event, ErrorEvent):
            yield _sse(
                "error",
                {
                    "message": event.message,
                    "source": event.source,
                },
            )
            continue

        # Done
        if isinstance(event, DoneEvent):
            yield _sse(
                "done",
                {
                    "reason": event.reason,
                },
            )
            break