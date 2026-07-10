from __future__ import annotations
from collections.abc import AsyncIterator
from agents import RunResultStreaming
from openai.types.responses import ResponseTextDeltaEvent

from agentic_stock_tracker.streaming.events import (
    AgentCompletedEvent,
    AgentHandoffEvent,
    AgentStartedEvent,
    DoneEvent,
    ErrorEvent,
    FinalOutputEvent,
    StatusEvent,
    TextDeltaEvent,
    ToolCallEvent,
    ToolResultEvent,
)
from agentic_stock_tracker.agents_def import ORCHESTRATOR_AGENT_NAME


def _name_of(value: object) -> str:
    if isinstance(value, dict):
        name = value.get("name")
        if isinstance(name, str):
            return name

    name = getattr(value, "name", None)
    if isinstance(name, str):
        return name

    return str(value)

async def stream_agent_events(
    result: RunResultStreaming,
) -> AsyncIterator:
    """
    Converts OpenAI Agents SDK events into internal stream events.

    This layer is intentionally independent of the frontend protocol.
    """

    current_agent = ORCHESTRATOR_AGENT_NAME

    yield StatusEvent("Initializing stock analysis workflow...")
    yield AgentStartedEvent(current_agent)

    try:
        async for event in result.stream_events():

            event_type = getattr(event, "type", "")

            # Streaming LLM text
            if (
                event_type == "raw_response_event"
                and isinstance(event.data, ResponseTextDeltaEvent)
            ):
                yield TextDeltaEvent(
                    agent=current_agent,
                    delta=event.data.delta,
                )
                continue

            # Agent updated (handoff)
            if event_type == "agent_updated_stream_event":

                previous_agent = current_agent
                current_agent = _name_of(event.new_agent)

                yield AgentHandoffEvent(
                    from_agent=previous_agent,
                    to_agent=current_agent,
                )

                yield AgentStartedEvent(current_agent)

                continue

            # Tool call started
            if event_type == "run_item_stream_event":

                item = getattr(event, "item", None)

                if item is None:
                    continue

                item_type = getattr(item, "type", "")

                if item_type == "tool_call_item":
                    raw_item = item.raw_item

                    yield ToolCallEvent(
                        agent=current_agent,
                        tool=_name_of(raw_item),
                        arguments=(
                            raw_item.get("arguments")
                            if isinstance(raw_item, dict)
                            else getattr(raw_item, "arguments", None)
                        ),
                    )

                    continue

                if item_type == "tool_call_output_item":
                    raw_item = item.raw_item

                    yield ToolResultEvent(
                        agent=current_agent,
                        tool=_name_of(raw_item),
                        result=(
                            raw_item.get("output")
                            if isinstance(raw_item, dict)
                            else getattr(raw_item, "output", None)
                        ),
                    )

                    continue

                if item_type == "message_output_item":

                    yield AgentCompletedEvent(current_agent)

                    continue

        # Final structured output
        if result.final_output is not None:
            yield FinalOutputEvent(result.final_output)

        yield DoneEvent()

    except Exception as exc:

        yield ErrorEvent(
            message=str(exc),
            source=current_agent,
        )

        yield DoneEvent(reason="failed")