Here's the full plan of action.

**1. Environment setup**

Install `openai-agents` (the Agents SDK), `finnhub-python`, `pydantic`, `python-dotenv`, and `numpy`/`pandas` for the ATR/volatility math. Get a free Finnhub API key (sign up, free tier gives you ~60 calls/min, candle data, quote data, and news). Get your Ollama Cloud endpoint + API key set up. Store both as env vars.

**2. Model wiring**

Create one shared helper that builds an `AsyncOpenAI`-compatible client pointed at Ollama Cloud's base URL with your API key, then wrap models per agent using that client (the SDK lets you pass a custom client per `Agent` via `OpenAIChatCompletionsModel`). Use a smaller/faster model for the Data Agent (it's just calling Finnhub and formatting), and your strongest available model for the Orchestrator (it needs to synthesize and explain).

**3. Deterministic position-sizing module (plain Python, no LLM)**

Build this first, independently, before touching agents at all — it's the core piece you don't want an LLM anywhere near.

- Function to compute ATR (Average True Range) from recent OHLC candles — pick a lookback window, 14 days is standard.
- Function `position_size(budget, current_price, atr, risk_pct=0.02)` that returns shares to buy: risk amount = budget × risk_pct; shares = risk amount / atr (or a multiple of ATR as your stop distance, e.g. 1.5×ATR — decide and document your formula clearly since you'll need to explain it).
- Clamp result so cost (shares × price) never exceeds budget — important edge case people forget.
- Write this as a standalone, testable function with unit tests against known values before it ever touches an agent. This is the trust anchor of your whole system.

**4. Data Agent**

- `@function_tool` wrapping `finnhub_client.stock_candles(...)` for historical OHLCV (needed for ATR calc) and `finnhub_client.quote(...)` for current price/volume.
- Optionally a second tool wrapping `finnhub_client.company_news(...)` for recent headlines, only if you want the Analysis Agent to factor in news sentiment later — skip this in v1 to keep scope tight.
- Agent instructions: "given a ticker, fetch current quote and N days of candle data, return clean structured data, do not analyze or recommend."
- Give it an `output_type` Pydantic model (ticker, current_price, candles list, volume) so its output is consumable programmatically by the next step, not freeform text.

**5. Analysis Agent**

- Receives the Data Agent's structured output as input.
- Has access to your deterministic position-sizing function as a `@function_tool` (so the LLM calls it rather than computing itself — this is key, it forces the math through your tested code path instead of the model's arithmetic).
- Also computes/derives simple trend signals itself in a tool function (e.g., SMA20 vs SMA50 crossover, recent momentum %) rather than asking the LLM to eyeball numbers — same reasoning as the ATR decision.
- LLM's actual job: given the signals (trend direction, momentum) and the position-size tool's output, decide buy/sell/hold and produce a short rationale. Constrain it with an `output_type` Pydantic model: `action: Literal["buy","sell","hold"]`, `shares: int`, `est_cost: float`, `confidence: str`, `rationale: str`.

**6. Orchestrator (your "communication" agent)**

- This is what the user talks to. Wire Data Agent and Analysis Agent in as tools via `data_agent.as_tool(...)` and `analysis_agent.as_tool(...)`.
- Instructions: parse ticker + budget from user message, call Data Agent tool, pass result to Analysis Agent tool, then present the final recommendation in plain language, citing the actual numbers (don't let it restate different numbers than what the tools returned — instruct it explicitly to use the tool output verbatim for figures).
- This agent doesn't need `output_type` constraints since its job is the human-facing explanation, but keep its system prompt tight about not inventing numbers.

**7. Testing order**

1. Unit test the position-sizing math standalone (no agents, no LLM involved).
2. Run Data Agent alone on a ticker like AAPL, confirm structured output looks right.
3. Run Analysis Agent alone, feeding it a hardcoded Data Agent output, confirm it calls the position-sizing tool correctly and returns sane buy/sell/hold + shares.
4. Wire the Orchestrator and run the full pipeline end-to-end on 2-3 tickers, compare manually against what you'd expect from raw chart-watching.

**8. Stretch goals once core works**

- Swap the Finnhub function tool for an MCP server (community Alpha Vantage/Finnhub MCP servers exist on GitHub) to get hands-on with MCP without changing your orchestration code.
- Add the news/sentiment tool to the Data Agent and let Analysis Agent weight it lightly (still keep buy/sell decision rule-driven; LLM should only nudge, not override, sizing math).
- Add a simple backtest mode: run the same pipeline against historical dates and log decisions vs. actual subsequent price movement, just to sanity-check the deterministic sizing logic isn't producing nonsense.

Decide the exact ATR risk formula (risk_pct value, stop-distance multiplier) before step 3 — want help working through what reasonable defaults look like, or do you already have numbers in mind?