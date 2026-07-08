from __future__ import annotations
from pydantic import BaseModel, Field

class UserInput(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    budget: float = Field(..., description="Available budget")
    existing_shares: int = Field(0, description="Existing shares held")
    existing_avg_cost: float = Field(0.0, description="Average cost of existing shares")  # for P&L context in rationale