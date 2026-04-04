"""
app/main.py

FastAPI application entry-point for PhysioDotAI.
"""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.query_routes import router as query_router
from app.api.kb_routes import router as kb_router
from config.settings import settings

# Ensure all required data directories exist on startup
settings.ensure_dirs()

app = FastAPI(
    title="PhysioDotAI",
    version="1.0.0",
    description=(
        "Clinical knowledge retrieval AI assistant for physiotherapists. "
        "Answers are grounded in physiotherapy textbooks and PDFs via RAG."
    ),
)

# ── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────────────────────────
app.include_router(query_router, prefix="/api/v1", tags=["query"])
app.include_router(kb_router, prefix="/api/v1", tags=["knowledge-base"])


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok", "service": "PhysioDotAI"}
