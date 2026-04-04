"""
app/rag/retriever.py

FAISS-based semantic retrieval wrapper.
Embeds the query and returns the top-K most similar chunks from the store.
"""

from __future__ import annotations

import logging
from typing import List

from app.embeddings.embedder import embed_query
from app.vectorstore.faiss_store import get_store
from config.settings import settings

logger = logging.getLogger(__name__)


def semantic_search(query: str, top_k: int | None = None) -> List[dict]:
    """
    Embed the query and retrieve top-k semantically similar chunks.

    Returns:
        List of dicts: {text, score, metadata}
    """
    k = top_k or settings.retrieval_top_k
    store = get_store()

    query_vector = embed_query(query)
    results = store.similarity_search(query_vector, top_k=k)

    logger.debug("Semantic search returned %d results for query: %.80s", len(results), query)
    return results
