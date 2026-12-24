"""
app/embeddings/embedder.py

Azure OpenAI embedding wrapper with batching and retry logic.
Produces normalised vectors suitable for cosine similarity via FAISS IndexFlatIP.
"""

from __future__ import annotations

import logging
from typing import List

import numpy as np
from openai import AzureOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings

logger = logging.getLogger(__name__)

# Lazy Azure OpenAI client.
_client: AzureOpenAI | None = None


def _get_client() -> AzureOpenAI:
    global _client
    if _client is None:
        if not settings.azure_endpoint or not settings.api_key:
            raise RuntimeError("Azure OpenAI embedding credentials are not configured.")
        _client = AzureOpenAI(
            azure_endpoint=settings.azure_endpoint,
            api_key=settings.api_key,
            api_version=settings.api_version,
        )
    return _client

# Maximum texts per API call (Azure OAI limit is 2048 for batch embedding)
_BATCH_SIZE = 512


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _embed_batch(texts: List[str]) -> List[List[float]]:
    """Call the Azure OpenAI embedding API for a single batch of texts."""
    response = _get_client().embeddings.create(
        model=settings.embedding_deployment,
        input=texts,
    )
    return [item.embedding for item in response.data]


def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Embed a list of texts and return L2-normalised vectors as a float32 ndarray.

    Shape: (len(texts), embedding_dim)
    Normalised vectors allow dot-product search (IndexFlatIP) to act as cosine similarity.
    """
    if not texts:
        raise ValueError("embed_texts received an empty list.")

    all_embeddings: List[List[float]] = []

    for i in range(0, len(texts), _BATCH_SIZE):
        batch = texts[i : i + _BATCH_SIZE]
        logger.debug("Embedding batch %d–%d of %d texts.", i, i + len(batch), len(texts))
        all_embeddings.extend(_embed_batch(batch))

    vectors = np.array(all_embeddings, dtype=np.float32)

    # L2-normalise each vector so dot product == cosine similarity
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1e-10, norms)  # avoid division by zero
    vectors = vectors / norms

    return vectors


def embed_query(query: str) -> np.ndarray:
    """
    Embed a single query string.

    Returns a 2-D ndarray of shape (1, embedding_dim) for FAISS compatibility.
    """
    return embed_texts([query])
