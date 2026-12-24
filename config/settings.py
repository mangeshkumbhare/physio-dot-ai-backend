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

    # ── Azure OpenAI ────────────────────────────────────────────────────────
    # Field names match .env variable names exactly (case-insensitive)
    azure_endpoint: str = ""              # env: AZURE_ENDPOINT
    api_key: str = ""                     # env: API_KEY
    api_version: str = "2024-12-01-preview"  # env: API_VERSION
    azure_deployment: str = "gpt-5.2"    # env: AZURE_DEPLOYMENT (chat model)
    embedding_deployment: str = "text-embedding-3-small"  # env: EMBEDDING_DEPLOYMENT

    # ── Reranker ────────────────────────────────────────────────────────────
    reranker_model: str = "BAAI/bge-reranker-base"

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
    knowledge_base_dir: Path = PROJECT_ROOT / "knowledge_base"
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
