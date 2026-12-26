"""
config/settings.py

Centralised configuration loaded from environment variables / .env file.
All paths are resolved relative to the project root so the app can be run
from any working directory.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root is the directory that contains this config/ folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── OpenRouter chat ─────────────────────────────────────────────────────
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "deepseek/deepseek-v4-flash"

    # ── Local embeddings ────────────────────────────────────────────────────
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # ── Reranker ────────────────────────────────────────────────────────────
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # ── Priority source (Feedback Learning Node) ───────────────────────────
    # The "Fine tuned by Dr. Sharvari Kumbhare" PDF has highest retrieval
    # priority and overrides all other sources when present.
    priority_source_boost: float = 0.15
    priority_source_identifiers: List[str] = [
        "dr. sharvari kumbhare",
        "fine tuned by dr. sharvari",
        "sharvari kumbhare",
    ]

    # ── Retrieval parameters ────────────────────────────────────────────────
    retrieval_top_k: int = 30   # initial hybrid retrieval pool
    rerank_top_k: int = 5       # chunks sent to LLM after reranking
    min_rerank_score: float = -2.0

    # ── Data paths (resolved to absolute) ──────────────────────────────────
    faiss_index_path: Path = PROJECT_ROOT / "data" / "faiss_index" / "index.faiss"
    docstore_path: Path = PROJECT_ROOT / "data" / "faiss_index" / "docstore.json"
    manifest_path: Path = PROJECT_ROOT / "data" / "faiss_index" / "manifest.json"
    knowledge_base_dir: Path = PROJECT_ROOT.parent / "knowledge_base"
    processed_chunks_dir: Path = PROJECT_ROOT / "data" / "processed_chunks"

    # ── API ─────────────────────────────────────────────────────────────────
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "https://physiodotai.com",
        "https://www.physiodotai.com",
        "https://app.physiodotai.com",
    ]

    def ensure_dirs(self) -> None:
        """Create all required data directories if they do not exist."""
        for d in [
            self.faiss_index_path.parent,
            self.knowledge_base_dir,
            self.processed_chunks_dir,
        ]:
            d.mkdir(parents=True, exist_ok=True)


settings = Settings()
