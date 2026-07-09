from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from agentic_stock_tracker.api.routes.analyze import router as analyze_router


app = FastAPI(
    title="Stock Tracker Agents API",
    description="AI-powered stock analysis backend built with OpenAI Agents SDK, FastAPI, and Ollama.",
    version="1.0.0",
)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routers
app.include_router(analyze_router)


# Health Check
@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "agentic-stock-tracker-api",
    }


@app.get("/", tags=["Health"])
async def root() -> dict[str, str]:
    return {
        "message": "Stock Tracker Agents API is running.",
        "docs": "/docs",
        "health": "/health",
    }