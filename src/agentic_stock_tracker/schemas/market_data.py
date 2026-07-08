from __future__ import annotations
from pydantic import BaseModel, Field

class OHLCVRecord(BaseModel):
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    open: float = Field(..., description="Opening price")
    high: float = Field(..., description="Highest price")
    low: float = Field(..., description="Lowest price")
    close: float = Field(..., description="Closing price")
    volume: int = Field(..., description="Trading volume")



class FinnhubQuote(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    open: float = Field(..., description="Opening price")
    high: float = Field(..., description="Highest price")
    low: float = Field(..., description="Lowest price")
    close: float = Field(..., description="Closing price")
    previous_close: float = Field(..., description="Previous closing price")
    change: float = Field(..., description="Change in price")
    change_percent: float = Field(..., description="Change in percentage")
    timestamp: int = Field(..., description="Timestamp")


class SeventyFiveDayOHLC(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    start_date: str = Field(..., description="Start date in YYYY-MM-DD format")
    end_date: str = Field(..., description="End date in YYYY-MM-DD format")
    candle_count: int = Field(..., description="Number of candles in the history")      # explicit so agent/instructions can reference it
    data: list[OHLCVRecord] = Field(..., description="List of OHLCV records")
    latest: OHLCVRecord = Field(..., description="Latest OHLCV record")



class NewsArticle(BaseModel):
    id: int = Field(..., description="Article ID")
    category: str = Field(..., description="Article category")
    datetime: int = Field(..., description="Article publication timestamp")
    headline: str = Field(..., description="Article headline")
    source: str = Field(..., description="Article source")
    summary: str = Field(..., description="Article summary")
    url: str = Field(..., description="Article URL")


class CompanyNewsResponse(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    from_date: str = Field(..., description="From date in YYYY-MM-DD format")
    to_date: str = Field(..., description="To date in YYYY-MM-DD format")
    articles: list[NewsArticle] = Field(..., description="List of news articles")


class DataAgentOutput(BaseModel):
    current_quote: FinnhubQuote = Field(..., description="Current stock quote")
    ohlc_history: SeventyFiveDayOHLC = Field(..., description="OHLC history for the past 75 days")
    news: CompanyNewsResponse = Field(..., description="Company news response")
