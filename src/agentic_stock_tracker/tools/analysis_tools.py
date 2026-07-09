from agents import function_tool
from agentic_stock_tracker.schemas.market_data import OHLCVRecord
from agentic_stock_tracker.schemas.analysis import PositionSizeOutput,TrendSignals
import pandas as pd
import json
from datetime import datetime, timedelta
import yfinance as yf

def _atr(ohlc: pd.DataFrame, lookback: int = 14) -> float:
    """SMA of True Range. Expects columns High, Low, Close oldest->newest."""
    high, low, close = ohlc['High'], ohlc['Low'], ohlc['Close']
    prev_close = close.shift(1)
    tr = pd.concat([
        (high - low).abs(),
        (high - prev_close).abs(),
        (low  - prev_close).abs(),
    ], axis=1).max(axis=1)
    tr = tr.fillna(high - low)   # first row has no prev_close
    return float(tr.rolling(window=lookback, min_periods=1).mean().iloc[-1])


def _position_size(
    budget: float,
    current_price: float,
    atr_value: float,
    risk_pct: float = 0.02,
    atr_multiple: float = 1.5,
) -> dict:
    if budget <= 0 or current_price <= 0 or risk_pct <= 0 or atr_multiple <= 0 or atr_value <= 0:
        return {'shares': 0, 'est_cost': 0.0, 'risk_amount': 0.0,
                'risk_distance': 0.0, 'zero_shares_reason': 'invalid inputs'}

    risk_pct      = min(risk_pct, 0.1)   # guardrail: cap at 10%
    risk_distance = atr_value * atr_multiple
    risk_amount   = budget * risk_pct
    shares        = max(0, int(risk_amount / risk_distance))

    zero_reason = ''
    if shares == 0:
        zero_reason = (
            f'ATR-based stop distance (${risk_distance:.2f}) exceeds the '
            f'2% risk budget (${risk_amount:.2f}) — risk math prevents '
            f'buying even 1 share at this volatility and budget size.'
        )

    # clamp so cost never exceeds full budget
    if shares * current_price > budget:
        shares = int(budget // current_price)

    return {
        'shares': shares,
        'est_cost': round(shares * current_price, 2),
        'risk_amount': round(risk_amount, 2),
        'risk_distance': round(risk_distance, 4),
        'zero_shares_reason': zero_reason,
    }


@function_tool
def compute_position_size(
    budget: float,
    ohlc_history: list[OHLCVRecord] | str,
    current_price: float | None = None,
    existing_shares: int = 0,
    risk_pct: float = 0.02,
    atr_multiple: float = 1.5,
    atr_lookback: int = 14,
) -> PositionSizeOutput:
    """
    Compute deterministic ATR-based position size from available cash budget.
    Budget = fresh cash to spend; NOT reduced by existing holdings.
    existing_shares is passed for context (existing_exposure calculation) only.
    Always use this tool's output verbatim — never calculate shares yourself.

    When shares=0, read zero_shares_reason — it explains whether this is due
    to ATR/volatility math or invalid inputs, NOT a recommendation to hold.

    Args:
        budget: fresh cash available (not reduced by existing position)
        ohlc_history: OHLCVRecord list oldest-first (SeventyFiveDayOHLC.data)
        current_price: live price; if omitted uses latest candle close
        existing_shares: shares already held (context only, does not affect sizing)
        risk_pct: fraction of budget to risk on stop-out (default 0.02 = 2%, max 0.10)
        atr_multiple: stop distance in ATR multiples (default 1.5)
        atr_lookback: ATR rolling period (default 14)
    """
    if isinstance(ohlc_history, str):
        ohlc_history = json.loads(ohlc_history)

    if not ohlc_history:
        raise ValueError('ohlc_history must contain at least one candle')

    records = [
        c.model_dump() if isinstance(c, OHLCVRecord)
        else OHLCVRecord.model_validate(c).model_dump()
        for c in ohlc_history
    ]
    df = pd.DataFrame(records).rename(
        columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close'}
    )

    price             = current_price if current_price is not None else float(df['Close'].iloc[-1])
    existing_exposure = round(existing_shares * price, 2)
    atr_value         = _atr(df, lookback=atr_lookback)
    sizing            = _position_size(budget, price, atr_value, risk_pct, atr_multiple)

    return PositionSizeOutput(
        shares=sizing['shares'],
        est_cost=sizing['est_cost'],
        risk_amount=sizing['risk_amount'],
        atr=round(atr_value, 4),
        risk_distance=sizing['risk_distance'],
        current_price=price,
        effective_budget=budget,
        existing_exposure=existing_exposure,
        zero_shares_reason=sizing['zero_shares_reason'],
    )

@function_tool
def compute_trend_signals(ohlc_history: list[OHLCVRecord] | str) -> TrendSignals:
    """
    Compute deterministic trend signals from OHLC candle history.
    Call this EXACTLY ONCE per analysis run — do not re-call to get a different result.

    SMA50 is only computed when >= 50 candles are available (sma_50_is_real=True).
    When fewer candles exist, trend falls back to price-vs-SMA20 + momentum.
    sma_50 will be None in that case — do not cite it in rationale.

    Args:
        ohlc_history: OHLCVRecord list oldest-first (SeventyFiveDayOHLC.data)
    """
    if isinstance(ohlc_history, str):
        ohlc_history = json.loads(ohlc_history)

    records = [
        c.model_dump() if isinstance(c, OHLCVRecord)
        else OHLCVRecord.model_validate(c).model_dump()
        for c in ohlc_history
    ]

    closes = pd.Series([r['close'] for r in records])
    n      = len(closes)

    # SMA20: always computable when n >= 20; else mean of available closes
    sma_20 = (
        float(closes.rolling(20, min_periods=20).mean().iloc[-1])
        if n >= 20 else float(closes.mean())
    )

    # FIX: SMA50 only computed when genuinely >= 50 candles are present.
    # Previously fell back to closes.mean() which is NOT SMA50 — that caused
    # sma_20 ≈ sma_50 artificially, forcing neutral signals on bullish stocks.
    sma_50_is_real = n >= 50
    sma_50 = (
        float(closes.rolling(50, min_periods=50).mean().iloc[-1])
        if sma_50_is_real else None
    )

    momentum_pct = float((closes.iloc[-1] - closes.iloc[0]) / closes.iloc[0] * 100)
    current      = float(closes.iloc[-1])

    # Trend logic: use SMA20 vs SMA50 crossover when both available,
    # else fall back to price vs SMA20 + momentum direction.
    if sma_50_is_real and sma_50 is not None:
        if sma_20 > sma_50 and momentum_pct > 0:
            trend = 'bullish'
        elif sma_20 < sma_50 and momentum_pct < 0:
            trend = 'bearish'
        else:
            trend = 'neutral'
    else:
        # Fallback: price position relative to SMA20 + momentum direction
        if current > sma_20 and momentum_pct > 0:
            trend = 'bullish'
        elif current < sma_20 and momentum_pct < 0:
            trend = 'bearish'
        else:
            trend = 'neutral'

    return TrendSignals(
        sma_20=round(sma_20, 2),
        sma_50=round(sma_50, 2) if sma_50 is not None else None,
        sma_50_is_real=sma_50_is_real,
        momentum_pct=round(momentum_pct, 2),
        trend=trend,
    )