from agents import (
    Agent,
    ModelSettings, OpenAIChatCompletionsModel,
)
from agentic_stock_tracker.agents_def.prompts.analysis_agent import ANALYSIS_AGENT_INSTRUCTIONS
from agentic_stock_tracker.schemas.analysis import Recommendation
from agentic_stock_tracker.tools.analysis_tools import compute_position_size, compute_trend_signals
from agentic_stock_tracker.config import ollama_client,settings

analysis_agent = Agent(
    name='AnalysisAgent',
    instructions=ANALYSIS_AGENT_INSTRUCTIONS,
    model=OpenAIChatCompletionsModel(
        model=settings.analysis_model,
        openai_client=ollama_client,
    ),
    tools=[compute_trend_signals, compute_position_size],
    output_type=Recommendation,
    model_settings=ModelSettings(tool_choice='auto'),
    handoff_description=(
        'Use once current price, OHLC history, and recent news for a ticker '
        'have been fetched. Pass ticker, budget, existing_shares, candle_count, '
        'and all fetched data. Returns structured buy/sell/hold recommendation.'
    ),
)