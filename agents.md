# Agent Instructions for `agentic-stock-tracker-backend`

## Canonical project guide

This repository is a Python backend for stock analysis, built around the OpenAI Agents SDK, FastAPI, Finnhub, and Ollama.
If you are an agent working in this workspace, read this file first.
If you were directed here from `claude.md`, treat this file as the source of truth.

## What this codebase does

The app exposes a FastAPI service that streams a stock-analysis workflow.
The workflow is orchestrated by an `OrchestratorAgent`, which can call:

- `DataAgent` for quote, OHLC history, and company news
- `AnalysisAgent` for deterministic analysis and recommendation logic
- `ReportingAgent` for push notification delivery

The user-facing API is primarily the `/api/analyze` endpoint, which returns server-sent events.

## Repository layout

- `main.py` is the local entrypoint used for `uv run main.py`.
- `src/agentic_stock_tracker/api/` contains the FastAPI app and routes.
- `src/agentic_stock_tracker/core/runner.py` starts the agent workflow.
- `src/agentic_stock_tracker/agents_def/` contains agent definitions and prompts.
- `src/agentic_stock_tracker/tools/` contains function tools used by agents.
- `src/agentic_stock_tracker/schemas/` contains Pydantic models for structured inputs and outputs.
- `src/agentic_stock_tracker/streaming/` translates SDK events into SSE-compatible events.
- `src/agentic_stock_tracker/config.py` loads environment settings and initializes shared clients.

## Startup flow

1. `main.py` imports `agentic_stock_tracker.api.app:app`.
2. `api/app.py` creates the FastAPI app and registers routes.
3. `api/routes/analyze.py` calls `core.runner.run_analysis_stream()`.
4. `core/runner.py` runs the orchestrator through `Runner.run_streamed(...)`.
5. `streaming/event_stream.py` converts SDK events into internal stream events.
6. `streaming/vercel_ai.py` serializes those events into SSE messages.

## Runtime dependencies

The project expects these environment variables to be available through `.env` or the shell:

- `OLLAMA_BASE_URL`
- `OLLAMA_API_KEY`
- `FINNHUB_API_KEY`
- `PUSHOVER_APP_TOKEN`
- `PUSHOVER_USER_API_KEY`
- `ORCHESTRATOR_MODEL`
- `DATA_MODEL`
- `ANALYSIS_MODEL`
- `REPORTING_MODEL`
- `OPENAI_API_KEY` for trace export to the OpenAI platform

## Important implementation rules

- Keep deterministic financial math in plain Python tools, not inside prompts.
- Preserve the structured model outputs in `schemas/`; downstream agents depend on them.
- Do not introduce circular imports between `agents_def/__init__.py` and individual agent modules.
- Prefer importing concrete agent objects from their module files when wiring agents together.
- Treat the streaming layer as an adapter: it should translate SDK events, not embed business logic.
- When handling SDK event objects, be defensive about object-vs-dict payloads.

## Key codepaths

- `src/agentic_stock_tracker/tools/data_tools.py` fetches quote, OHLC, and news data.
- `src/agentic_stock_tracker/tools/analysis_tools.py` holds deterministic analysis helpers.
- `src/agentic_stock_tracker/agents_def/data_agent.py` defines the data agent.
- `src/agentic_stock_tracker/agents_def/analysis_agent.py` defines the analysis agent.
- `src/agentic_stock_tracker/agents_def/reporting_agent.py` defines the reporting agent.
- `src/agentic_stock_tracker/agents_def/orchestrator_agent.py` wires sub-agents into the orchestrator.
- `src/agentic_stock_tracker/core/runner.py` is the main workflow entrypoint.
- `src/agentic_stock_tracker/streaming/event_stream.py` is the most brittle translation layer and should be edited carefully.

## Editing guidance for future agents

- Make the smallest change that fixes the issue.
- Validate import paths after editing agent wiring or streaming code.
- If a change affects runtime behavior, verify the main path with `uv run main.py` or an equivalent targeted import check.
- Do not rewrite unrelated files or refactor broadly unless the task explicitly requires it.
- Preserve the current FastAPI + Agents SDK architecture unless the user asks for a redesign.

## Useful commands

- Run the app: `uv run main.py`
- Import check: `uv run python -c "import main"`
- Tests, if added later: `uv run pytest`

## Notes for maintainers

This repo is actively evolving. If you add a new subsystem, update this file so agents have a current map of the codebase and the runtime dependencies.