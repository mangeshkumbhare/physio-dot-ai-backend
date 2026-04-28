"""
app/main.py

FastAPI application entry-point for PhysioDotAI.
"""

from __future__ import annotations

import os

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.query_routes import router as query_router
from app.api.kb_routes import router as kb_router
from app.api.feedback_routes import router as feedback_router
from config.settings import settings

# Ensure all required data directories exist on startup
settings.ensure_dirs()

app = FastAPI(
    title="PhysioDotAI",
    version="2.0.0",
    description=(
        "Clinical knowledge retrieval AI assistant for physiotherapists. "
        "Answers are grounded in physiotherapy textbooks and PDFs via RAG. "
        "Includes faithfulness scoring, streaming SSE, and feedback collection."
    ),
)

# ── Security Headers Middleware ─────────────────────────────────────────────

@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    """Add HTTP security headers to every response."""
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


# ── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key", "Authorization"],
)

# ── Routers ─────────────────────────────────────────────────────────────────
app.include_router(query_router, prefix="/api/v1", tags=["query"])
app.include_router(kb_router, prefix="/api/v1", tags=["knowledge-base"])
app.include_router(feedback_router, prefix="/api/v1", tags=["feedback"])


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok", "service": "PhysioDotAI", "version": "2.0.0"}
