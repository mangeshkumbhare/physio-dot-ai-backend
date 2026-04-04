"""
app/rag/reranker.py

Cross-encoder reranker using BAAI/bge-reranker-large (or the model
configured in settings.reranker_model).

The cross-encoder scores each (query, passage) pair jointly, giving much
higher relevance precision than bi-encoder cosine similarity alone.

Model is loaded once as a lazy singleton; inference is synchronous (CPU-safe).
"""

from __future__ import annotations

import logging
import os
import warnings
from typing import List

from config.settings import settings

logger = logging.getLogger(__name__)

# Suppress noisy HuggingFace / transformers warnings
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_IMPLICIT_TOKEN", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
warnings.filterwarnings("ignore", message=".*unauthenticated requests.*")
warnings.filterwarnings("ignore", message=".*UNEXPECTED.*")

# Also suppress the huggingface_hub logger directly
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub.utils._http").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)

# ── Lazy singleton ────────────────────────────────────────────────────────────
_reranker = None


def _get_reranker():
    """Load and cache the cross-encoder model."""
    global _reranker
    if _reranker is None:
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        from sentence_transformers import CrossEncoder

        logger.info("Loading reranker model: %s", settings.reranker_model)
        # Suppress all model loading noise (tqdm, LOAD REPORT, UNEXPECTED keys)
        devnull = io.StringIO()
        with redirect_stdout(devnull), redirect_stderr(devnull), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _reranker = CrossEncoder(settings.reranker_model)
        logger.info("Reranker model loaded.")
    return _reranker


def rerank(query: str, chunks: List[dict], top_k: int | None = None) -> List[dict]:
    """
    Rerank a list of retrieved chunks using the cross-encoder.

    Args:
        query:   The user's question.
        chunks:  List of dicts produced by hybrid_search (must have "text" key).
        top_k:   Number of chunks to return after reranking.

    Returns:
        Top-k chunks sorted by reranker score (highest first), each with an
        added "rerank_score" key.
    """
    k = top_k or settings.rerank_top_k

    if not chunks:
        return []

    reranker = _get_reranker()

    # Build (query, passage) pairs
    pairs = [(query, chunk["text"]) for chunk in chunks]

    # Predict relevance scores (list of floats)
    scores = reranker.predict(pairs)

    # Attach scores and sort
    scored_chunks = [
        {**chunk, "rerank_score": float(score)}
        for chunk, score in zip(chunks, scores)
    ]
    scored_chunks.sort(key=lambda x: x["rerank_score"], reverse=True)

    top = scored_chunks[:k]
    logger.debug(
        "Reranked %d chunks → top %d. Top score: %.4f",
        len(chunks),
        len(top),
        top[0]["rerank_score"] if top else 0.0,
    )
    return top
