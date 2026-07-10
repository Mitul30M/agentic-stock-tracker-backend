
from agents import (
    Agent,
    OpenAIChatCompletionsModel,
)
from agentic_stock_tracker.agents_def.analysis_agent import analysis_agent
from agentic_stock_tracker.agents_def.data_agent import data_agent
from agentic_stock_tracker.agents_def.reporting_agent import reporting_agent
from agentic_stock_tracker.agents_def.prompts.orchestrator_agent import ORCHESTRATOR_AGENT_INSTRUCTIONS
from agentic_stock_tracker.config import ollama_client,settings

data_agent_tool      = data_agent.as_tool(
    tool_name='DataAgent',
    tool_description='Fetch current quote, 75-day OHLC history, and recent news for a ticker.',
)
analysis_agent_tool  = analysis_agent.as_tool(
    tool_name='AnalysisAgent',
    tool_description=(
        'Analyze stock data and return a structured buy/sell/hold recommendation '
        'with deterministic position sizing. Pass ticker, budget, existing_shares, '
        'candle_count, ohlc_history, current_price, and news.'
    ),
)
reporting_agent_tool = reporting_agent.as_tool(
    tool_name='ReportingAgent',
    tool_description='Send a push notification with top 5 news and the recommendation report.',
)

orchestrator_agent = Agent(
    name='OrchestratorAgent',
    instructions=ORCHESTRATOR_AGENT_INSTRUCTIONS,
    model=OpenAIChatCompletionsModel(
        model=settings.orchestrator_model,
        openai_client=ollama_client,
    ),
    tools=[data_agent_tool, analysis_agent_tool, reporting_agent_tool],
)