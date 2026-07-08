from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal


class TrendSignals(BaseModel):
    sma_20: float = Field(..., description="Simple Moving Average over 20 days")
    sma_50: float | None = Field(None, description="Simple Moving Average over 50 days")    # None when fewer than 50 candles available
    sma_50_is_real: bool = Field(..., description="Indicates if SMA50 is computable")
    momentum_pct: float = Field(..., description="Momentum percentage")
    trend: Literal['bullish', 'bearish', 'neutral'] = Field(..., description="Trend classification")


class PositionSizeOutput(BaseModel):
    shares: int = Field(..., description="Shares to BUY (0 if ATR math or budget returns zero)")
    est_cost: float = Field(..., description="Estimated cost")
    risk_amount: float = Field(..., description="Risk amount")
    atr: float = Field(..., description="Average True Range")
    risk_distance: float = Field(..., description="Risk distance")
    current_price: float = Field(..., description="Current price")
    effective_budget: float = Field(..., description="Effective budget (Option B: not reduced by existing exposure)")
    existing_exposure: float = Field(..., description="Existing exposure (current_price * existing_shares) — context only")
    zero_shares_reason: str = Field(..., description="Explains WHY shares=0 when it happens")


class Recommendation(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    action: Literal['buy', 'sell', 'hold'] = Field(..., description="Recommended action")
    shares: int = Field(..., description="Shares to BUY (0 if sell/hold)")
    suggested_sell_shares: int = Field(..., description="Shares to SELL from existing (0 if buy/hold)")
    est_cost: float = Field(..., description="Estimated cost")
    confidence: Literal['low', 'medium', 'high'] = Field(..., description="Confidence level")
    rationale: str = Field(..., description="Rationale for the recommendation")
