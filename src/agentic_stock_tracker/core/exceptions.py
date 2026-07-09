from __future__ import annotations


class StockTrackerError(Exception):
    """Base exception for the stock tracker application."""


class AgentExecutionError(StockTrackerError):
    """Raised when an agent execution fails."""


class InvalidAgentResponseError(StockTrackerError):
    """Raised when an agent returns an unexpected or invalid response."""


class ToolExecutionError(StockTrackerError):
    """Raised when a tool fails during execution."""


class DataFetchError(ToolExecutionError):
    """Raised when market data cannot be retrieved from an external provider."""


class AnalysisError(ToolExecutionError):
    """Raised when technical analysis calculations cannot be completed."""


class NotificationError(ToolExecutionError):
    """Raised when sending a notification fails."""


class ConfigurationError(StockTrackerError):
    """Raised when the application configuration is invalid."""


class StreamTranslationError(StockTrackerError):
    """Raised when SDK events cannot be translated into stream events."""