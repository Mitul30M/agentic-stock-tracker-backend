from agents import (
    Agent,
    ModelSettings, OpenAIChatCompletionsModel,
)
from agentic_stock_tracker.agents_def.prompts.data_agent import DATA_AGENT_INSTRUCTIONS
from agentic_stock_tracker.config import ollama_client,settings
from agentic_stock_tracker.schemas.market_data import DataAgentOutput
from agentic_stock_tracker.tools.data_tools import fetch_75day_ohlc, fetch_company_news, fetch_current_quote

data_agent = Agent(
    name='DataAgent',
    instructions=DATA_AGENT_INSTRUCTIONS,
    model=OpenAIChatCompletionsModel(
        model=settings.data_model,
        openai_client=ollama_client,
    ),
    tools=[fetch_current_quote, fetch_75day_ohlc, fetch_company_news],
    model_settings=ModelSettings(tool_choice='auto'),
    output_type=DataAgentOutput,
)