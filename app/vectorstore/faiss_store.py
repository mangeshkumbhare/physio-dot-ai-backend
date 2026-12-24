"""
app/vectorstore/faiss_store.py

FAISS-based vector store with a parallel JSON docstore for metadata and text.

Design:
  - IndexFlatIP (inner product) on L2-normalised vectors ≡ cosine similarity.
  - A JSON sidecar file stores the full chunk text and metadata, keyed by
    integer FAISS id.
  - The class exposes add_documents(), save(), load(), and similarity_search().
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import faiss
import numpy as np

from config.settings import settings

logger = logging.getLogger(__name__)


class FaissStore:
    """
    Manages a FAISS flat inner-product index alongside a JSON docstore.

    All vectors must be L2-normalised (as produced by embedder.embed_texts)
    so that inner product equals cosine similarity.
    """

    def __init__(
        self,
        index_path: str | Path | None = None,
        docstore_path: str | Path | None = None,
    ) -> None:
        self.index_path = Path(index_path or settings.faiss_index_path)
        self.docstore_path = Path(docstore_path or settings.docstore_path)

        # id → {text, metadata dict}
        self._docstore: Dict[int, dict] = {}
        self._index: faiss.IndexFlatIP | None = None

    # ── Build / populate ────────────────────────────────────────────────────

    def add_documents(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        metadatas: List[dict],
    ) -> None:
        """
        Add a batch of documents to the index.

        Args:
            texts:      Raw chunk texts.
            embeddings: L2-normalised float32 array of shape (N, dim).
            metadatas:  List of metadata dicts, one per text.
        """
        if len(texts) != embeddings.shape[0]:
            raise ValueError("texts and embeddings must have the same length.")

        dim = embeddings.shape[1]

        if self._index is None:
            self._index = faiss.IndexFlatIP(dim)
            logger.info("Initialised new FAISS IndexFlatIP with dim=%d.", dim)

        start_id = len(self._docstore)
        self._index.add(embeddings)

        for i, (text, meta) in enumerate(zip(texts, metadatas)):
            self._docstore[start_id + i] = {"text": text, "metadata": meta}

        logger.info("Added %d documents. Total in store: %d.", len(texts), len(self._docstore))

    # ── Persistence ─────────────────────────────────────────────────────────

    def save(self) -> None:
        """Persist the FAISS index and docstore to disk."""
        if self._index is None or self._index.ntotal == 0:
            raise RuntimeError("No documents in the store — nothing to save.")

        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(self.index_path))

        # JSON docstore: keys must be strings for JSON compatibility
        serialisable = {str(k): v for k, v in self._docstore.items()}
        self.docstore_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.docstore_path, "w", encoding="utf-8") as f:
            json.dump(serialisable, f, ensure_ascii=False, indent=2)

        logger.info(
            "Saved FAISS index (%d vectors) to '%s'.",
            self._index.ntotal,
            self.index_path,
        )

    def load(self) -> None:
        """Load the FAISS index and docstore from disk."""
        if not self.index_path.exists():
            raise FileNotFoundError(f"FAISS index not found at {self.index_path}.")
        if not self.docstore_path.exists():
            raise FileNotFoundError(f"Docstore not found at {self.docstore_path}.")

        self._index = faiss.read_index(str(self.index_path))

        with open(self.docstore_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self._docstore = {int(k): v for k, v in raw.items()}

        logger.info(
            "Loaded FAISS index with %d vectors from '%s'.",
            self._index.ntotal,
            self.index_path,
        )

    # ── Search ──────────────────────────────────────────────────────────────

    def similarity_search(
        self,
        query_vector: np.ndarray,
        top_k: int | None = None,
    ) -> List[dict]:
        """
        Return the top-k most similar chunks for a query vector.

        Args:
            query_vector: L2-normalised float32 array of shape (1, dim).
            top_k:        Number of results; defaults to settings.retrieval_top_k.

        Returns:
            List of dicts: {text, score, metadata}
        """
        if self._index is None or self._index.ntotal == 0:
            raise RuntimeError("FAISS index is empty. Run ingest_pdfs.py first.")

        k = min(top_k or settings.retrieval_top_k, self._index.ntotal)
        scores, indices = self._index.search(query_vector, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            doc = self._docstore.get(int(idx), {})
            results.append(
                {
                    "text": doc.get("text", ""),
                    "score": float(score),
                    "metadata": doc.get("metadata", {}),
                    "chunk_id": int(idx),
                }
            )

        return results

    @property
    def is_loaded(self) -> bool:
        return self._index is not None and self._index.ntotal > 0

    @property
    def document_count(self) -> int:
        return len(self._docstore)

    def get_all_texts(self) -> List[str]:
        """Return all stored texts (used by BM25 index builder)."""
        return [v["text"] for v in self._docstore.values()]

    def get_all_docs(self) -> List[dict]:
        """Return all stored documents as {text, metadata} dicts."""
        return [
            {
                "text": v["text"],
                "metadata": v["metadata"],
                "chunk_id": int(chunk_id),
            }
            for chunk_id, v in self._docstore.items()
        ]


# ── Singleton instance ───────────────────────────────────────────────────────
# Loaded lazily on first retrieval request.
_store: FaissStore | None = None


def get_store() -> FaissStore:
    """Return the lazily loaded FaissStore singleton."""
    global _store
    if _store is None:
        _store = FaissStore()
        _store.load()
    return _store


def invalidate_store_cache() -> None:
    """Drop the loaded FAISS singleton after knowledge-base re-indexing."""
    global _store
    _store = None
