from pydantic import BaseModel
from typing import Literal


class TrendSignals(BaseModel):
    sma_20: float
    sma_50: float | None    # None when fewer than 50 candles available
    sma_50_is_real: bool    # False = SMA50 not computable, trend used price vs SMA20
    momentum_pct: float
    trend: Literal['bullish', 'bearish', 'neutral']


class PositionSizeOutput(BaseModel):
    shares: int              # shares to BUY (0 if ATR math or budget returns zero)
    est_cost: float
    risk_amount: float
    atr: float
    risk_distance: float
    current_price: float
    effective_budget: float  # = budget (Option B: not reduced by existing exposure)
    existing_exposure: float # current_price * existing_shares — context only
    zero_shares_reason: str  # explains WHY shares=0 when it happens


class Recommendation(BaseModel):
    ticker: str
    action: Literal['buy', 'sell', 'hold']
    shares: int              # shares to BUY (0 if sell/hold)
    suggested_sell_shares: int  # shares to SELL from existing (0 if buy/hold)
    est_cost: float
    confidence: Literal['low', 'medium', 'high']
    rationale: str           # 2-3 sentences citing actual numbers from tools
