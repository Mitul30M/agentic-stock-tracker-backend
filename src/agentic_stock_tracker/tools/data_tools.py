
from datetime import datetime, timedelta
from agents import function_tool
from agentic_stock_tracker.config import finnhub_client
from agentic_stock_tracker.schemas.market_data import FinnhubQuote,OHLCVRecord,SeventyFiveDayOHLC,CompanyNewsResponse,NewsArticle
import pandas as pd
import yfinance as yf

@function_tool
def fetch_current_quote(
    *,
    ticker: str,
) -> FinnhubQuote | dict[str, str]:
    """
    Fetch the current live quote snapshot for a stock ticker via Finnhub.

    Args:
        ticker (str): Stock ticker symbol (e.g. 'AAPL')

    Returns:
        FinnhubQuote with open, high, low, close, previous_close,
        change, change_percent, and timestamp.
    """
    try:
        q = finnhub_client.quote(ticker)
        if not q or q.get('c', 0) == 0:
            return {'error': f'No quote data returned for {ticker} — check ticker symbol'}
        return FinnhubQuote(
            ticker=ticker.upper(),
            open=q['o'],
            high=q['h'],
            low=q['l'],
            close=q['c'],
            previous_close=q['pc'],
            change=q.get('d', round(q['c'] - q['pc'], 2)),
            change_percent=q.get('dp', round((q['c'] - q['pc']) / q['pc'] * 100, 4) if q['pc'] else 0.0),
            timestamp=q['t'],
        )
    except Exception as e:
        return {'error': f'Failed to fetch quote for {ticker}: {e}'}
    

@function_tool
def fetch_75day_ohlc(ticker: str) -> SeventyFiveDayOHLC | dict:
    """
    Fetch the last 75 calendar days of OHLCV data (~52 trading days)
    for a stock ticker via yfinance. 75 calendar days guarantees enough
    data for a real SMA50 calculation.

    Args:
        ticker (str): Stock ticker symbol (e.g. 'AAPL')

    Returns:
        SeventyFiveDayOHLC with full candle history, latest candle,
        and candle_count so downstream agents know how many rows are available.
    """
    try:
        end_date   = datetime.now()
        start_date = end_date - timedelta(days=75)

        raw = yf.download(
            ticker,
            start=start_date.strftime('%Y-%m-%d'),
            end=end_date.strftime('%Y-%m-%d'),
            progress=False,
            auto_adjust=False,
        )

        if raw.empty:
            return {'error': f'No historical data found for {ticker} — check ticker symbol'}

        # yfinance sometimes returns MultiIndex columns (Open, AAPL) etc.
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.get_level_values(0)

        raw = raw[['Open', 'High', 'Low', 'Close', 'Volume']]

        records = [
            OHLCVRecord(
                date=date.strftime('%Y-%m-%d'),
                open=round(float(row['Open']), 4),
                high=round(float(row['High']), 4),
                low=round(float(row['Low']), 4),
                close=round(float(row['Close']), 4),
                volume=int(row['Volume']),
            )
            for date, row in raw.iterrows()
        ]

        return SeventyFiveDayOHLC(
            ticker=ticker.upper(),
            start_date=records[0].date,
            end_date=records[-1].date,
            candle_count=len(records),
            data=records,
            latest=records[-1],
        )

    except Exception as e:
        return {'error': f'Failed to fetch 75-day OHLC for {ticker}: {e}'}

  
@function_tool
def fetch_company_news(ticker: str, days: int = 7) -> CompanyNewsResponse | dict:
    """
    Fetch recent company news for a stock ticker via Finnhub (free tier).
    Defaults to 7 days to avoid empty results on weekends/holidays.
    Capped at 15 articles to avoid flooding the context window.

    Args:
        ticker (str): Stock ticker symbol (e.g. 'AAPL')
        days (int): Number of past calendar days to fetch. Defaults to 7.

    Returns:
        CompanyNewsResponse with up to 15 recent articles.
    """
    try:
        if days <= 0:
            return {'error': 'days must be greater than 0'}

        end_date   = datetime.now()
        start_date = end_date - timedelta(days=days)

        raw_news = finnhub_client.company_news(
            ticker,
            _from=start_date.strftime('%Y-%m-%d'),
            to=end_date.strftime('%Y-%m-%d'),
        )

        # FIX: use .get() with defaults — Finnhub omits optional fields
        # on some articles, direct dict access would crash on missing keys.
        articles = [
            NewsArticle(
                id=article.get('id', 0),
                category=article.get('category', ''),
                datetime=article.get('datetime', 0),
                headline=article.get('headline', ''),
                source=article.get('source', ''),
                summary=article.get('summary', ''),
                url=article.get('url', ''),
            )
            for article in raw_news[:15]
            if article.get('headline')  # skip articles with no headline
        ]

        return CompanyNewsResponse(
            ticker=ticker.upper(),
            from_date=start_date.strftime('%Y-%m-%d'),
            to_date=end_date.strftime('%Y-%m-%d'),
            articles=articles,
        )

    except Exception as e:
        return {'error': f'Failed to fetch news for {ticker}: {e}'}