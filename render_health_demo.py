from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="PhysioDotAI Demo Health Service",
    description="Health-only demo; clinical RAG queries are not enabled.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://physiodotai.thephysiohub.in",
        "https://mangeshkumbhare.github.io",
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
        "service": "PhysioDotAI",
        "mode": "demo",
        "queries_enabled": False,
    }


@app.post("/api/v1/query")
def query_unavailable() -> None:
    raise HTTPException(
        status_code=503,
        detail=(
            "Clinical queries are not enabled on this free-tier demo. "
            "Deploy the full RAG backend to enable them."
        ),
    )
