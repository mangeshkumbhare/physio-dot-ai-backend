"""
app/rag/hybrid_search.py

Hybrid retrieval: combines FAISS semantic search (dense) with BM25 keyword
search (sparse) using Reciprocal Rank Fusion (RRF).

RRF formula:  score(d) = Σ 1 / (k + rank(d))   where k=60 (empirical constant)

The BM25 index is built lazily from the FAISS docstore on first call.
"""

from __future__ import annotations

import logging
import re
from typing import List

from rank_bm25 import BM25Okapi

from app.rag.retriever import semantic_search
from app.vectorstore.faiss_store import get_store
from config.settings import settings

logger = logging.getLogger(__name__)

_RRF_K = 60  # standard RRF constant

_ALIASES = {
    "acl": ("anterior", "cruciate", "ligament"),
    "pcl": ("posterior", "cruciate", "ligament"),
    "mcl": ("medial", "collateral", "ligament"),
    "lcl": ("lateral", "collateral", "ligament"),
    "pfps": ("patellofemoral", "pain", "syndrome"),
    "rom": ("range", "of", "motion"),
    "ami": ("arthrogenic", "muscle", "inhibition"),
}

_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "with",
}


def _tokenise(text: str) -> List[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    expanded: List[str] = []
    for token in tokens:
        if token in _STOPWORDS:
            continue
        expanded.append(token)
        expanded.extend(_ALIASES.get(token, ()))
    return expanded

# ── BM25 index (lazy singleton) ──────────────────────────────────────────────
_bm25: BM25Okapi | None = None
_bm25_docs: List[dict] | None = None  # parallel list to _bm25 corpus
_bm25_doc_count: int = 0  # track store size to detect changes


def invalidate_bm25_cache() -> None:
    """Force BM25 index rebuild on next search (call after re-ingestion)."""
    global _bm25, _bm25_docs, _bm25_doc_count
    _bm25 = None
    _bm25_docs = None
    _bm25_doc_count = 0
    logger.info("BM25 cache invalidated.")


def _get_bm25() -> tuple[BM25Okapi, List[dict]]:
    """Build and cache the BM25 index from the FAISS docstore."""
    global _bm25, _bm25_docs, _bm25_doc_count

    store = get_store()

    # Rebuild if cache is empty or store size changed (PDFs added/removed)
    if _bm25 is None or store.document_count != _bm25_doc_count:
        all_docs = store.get_all_docs()

        if not all_docs:
            raise RuntimeError("No documents in the vector store. Run ingest_pdfs.py first.")

        tokenised_corpus = [_tokenise(doc["text"]) for doc in all_docs]
        _bm25 = BM25Okapi(tokenised_corpus)
        _bm25_docs = all_docs
        _bm25_doc_count = store.document_count
        logger.info("BM25 index built over %d documents.", len(all_docs))

    return _bm25, _bm25_docs


def _bm25_search(query: str, top_k: int) -> List[dict]:
    """Return top-k BM25 results as {text, score, metadata} dicts."""
    bm25, docs = _get_bm25()
    tokenised_query = _tokenise(query)
    scores = bm25.get_scores(tokenised_query)

    # Pair each doc with its BM25 score and sort descending
    scored = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
    results = []
    for rank, (idx, score) in enumerate(scored):
        doc = docs[idx]
        results.append(
            {
                "text": doc["text"],
                "score": float(score),
                "metadata": doc.get("metadata", {}),
                "chunk_id": doc.get("chunk_id"),
                "_bm25_rank": rank,
            }
        )
    return results


def hybrid_search(query: str, top_k: int | None = None) -> List[dict]:
    """
    Perform hybrid retrieval and fuse results via Reciprocal Rank Fusion.

    Args:
        query:  Natural language query string.
        top_k:  Total number of results to return after fusion.

    Returns:
        List of dicts sorted by RRF score: {text, score, metadata}
    """
    k = top_k or settings.retrieval_top_k

    # Run both retrievers
    dense_results = semantic_search(query, top_k=k)
    sparse_results = _bm25_search(query, top_k=k)

    # Build RRF score map by stable FAISS chunk id when available.
    rrf_scores: dict[str, float] = {}
    result_map: dict[str, dict] = {}

    for rank, result in enumerate(dense_results):
        key = str(result.get("chunk_id", result["text"]))
        rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (_RRF_K + rank + 1)
        result_map[key] = result

    for rank, result in enumerate(sparse_results):
        key = str(result.get("chunk_id", result["text"]))
        rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (_RRF_K + rank + 1)
        if key not in result_map:
            result_map[key] = result

    # Sort by fused RRF score
    sorted_keys = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

    fused: List[dict] = []
    for key in sorted_keys[:k]:
        doc = result_map[key].copy()
        doc["score"] = rrf_scores[key]
        fused.append(doc)

    logger.info(
        "Hybrid search: %d dense + %d sparse → %d fused results.",
        len(dense_results),
        len(sparse_results),
        len(fused),
    )
    return fused
