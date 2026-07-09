from agents import (
    Agent,
    ModelSettings, OpenAIChatCompletionsModel,
)
from agentic_stock_tracker.agents_def.prompts.reporting_agent import REPORTING_AGENT_INSTRUCTIONS
from agentic_stock_tracker.config import ollama_client,settings
from agentic_stock_tracker.tools.notification_tools import send_push_notification

reporting_agent = Agent(
    name='ReportingAgent',
    instructions=REPORTING_AGENT_INSTRUCTIONS,
    model=OpenAIChatCompletionsModel(
        model=settings.reporting_model,
        openai_client=ollama_client,
    ),
    tools=[send_push_notification],
    model_settings=ModelSettings(tool_choice='auto'),
)