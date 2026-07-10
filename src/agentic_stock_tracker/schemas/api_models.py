from __future__ import annotations
from pydantic import BaseModel, Field

class AnalyzeRequest(BaseModel):
    prompt: str = Field(..., description="User-provided prompt for stock analysis")
    # ticker: str = Field(..., description="Stock ticker symbol")
    # budget: float = Field(..., description="Available budget")
    # existing_shares: int = Field(0, description="Existing shares held")