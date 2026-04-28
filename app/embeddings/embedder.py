"""
app/embeddings/embedder.py

Azure OpenAI embedding wrapper with batching and retry logic.
Produces normalised vectors suitable for cosine similarity via FAISS IndexFlatIP.

Supports both synchronous and async (parallel) embedding for multi-query retrieval.
"""

from __future__ import annotations

import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List

import numpy as np
from openai import AzureOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.telemetry import db_service
from config.settings import settings

logger = logging.getLogger(__name__)

# Azure OpenAI client (initialised once at module level)
_client = AzureOpenAI(
    azure_endpoint=settings.azure_endpoint,
    api_key=settings.api_key,
    api_version=settings.api_version,
)

# Maximum texts per API call (Azure OAI limit is 2048 for batch embedding)
_BATCH_SIZE = 512

# Thread pool for parallel embedding calls
_executor = ThreadPoolExecutor(max_workers=6)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _embed_batch(texts: List[str]) -> List[List[float]]:
    """Call the Azure OpenAI embedding API for a single batch of texts."""
    from datetime import datetime, timezone
    request_ts = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    try:
        response = _client.embeddings.create(
            model=settings.embedding_deployment,
            input=texts,
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        usage = response.usage
        db_service.log_llm_call(
            call_type="embedding",
            model_name=settings.embedding_deployment,
            query_preview=f"batch of {len(texts)} text(s)",
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=None,
            total_tokens=usage.total_tokens if usage else None,
            latency_ms=latency_ms,
            success=True,
            request_timestamp=request_ts.isoformat(),
            response_timestamp=datetime.now(timezone.utc).isoformat(),
        )
        return [item.embedding for item in response.data]
    except Exception as exc:
        latency_ms = (time.perf_counter() - t0) * 1000
        db_service.log_llm_call(
            call_type="embedding",
            model_name=settings.embedding_deployment,
            query_preview=f"batch of {len(texts)} text(s)",
            prompt_tokens=None,
            completion_tokens=None,
            total_tokens=None,
            latency_ms=latency_ms,
            success=False,
            error_message=str(exc)[:500],
            request_timestamp=request_ts.isoformat(),
            response_timestamp=datetime.now(timezone.utc).isoformat(),
        )
        raise  # re-raise so tenacity can retry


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


def embed_queries_parallel(queries: List[str]) -> List[np.ndarray]:
    """
    Embed multiple queries in parallel using a thread pool.

    Each query is embedded independently and concurrently, reducing total
    latency from N * RTT to ~1 * RTT for N queries.

    Returns a list of 2-D ndarrays, each of shape (1, embedding_dim).
    """
    if not queries:
        return []

    if len(queries) == 1:
        return [embed_query(queries[0])]

    futures = [_executor.submit(embed_query, q) for q in queries]
    results = []
    for future in futures:
        try:
            results.append(future.result(timeout=30))
        except Exception as exc:
            logger.error("Parallel embedding failed for a query: %s", exc)
            results.append(None)

    return results
