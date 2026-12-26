"""Local sentence-transformer embeddings normalised for FAISS cosine search."""

from __future__ import annotations

import logging
from typing import List

import numpy as np

from config.settings import settings

logger = logging.getLogger(__name__)

_model = None


def _get_model():
    """Load the local embedding model once, on first use."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        logger.info("Loading local embedding model: %s", settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model)
    return _model


def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Embed a list of texts and return L2-normalised vectors as a float32 ndarray.

    Shape: (len(texts), embedding_dim)
    Normalised vectors allow dot-product search (IndexFlatIP) to act as cosine similarity.
    """
    if not texts:
        raise ValueError("embed_texts received an empty list.")

    vectors = _get_model().encode(
        texts,
        batch_size=64,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return np.asarray(vectors, dtype=np.float32)


def embed_query(query: str) -> np.ndarray:
    """
    Embed a single query string.

    Returns a 2-D ndarray of shape (1, embedding_dim) for FAISS compatibility.
    """
    return embed_texts([query])
