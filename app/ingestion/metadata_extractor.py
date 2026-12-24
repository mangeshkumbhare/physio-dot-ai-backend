"""
app/ingestion/metadata_extractor.py

Enrich each chunk dict with standardised metadata fields.

The metadata schema per chunk:
  {
    "book":         str,   # textbook title
    "author":       str,   # author(s)
    "chapter":      str,   # chapter heading
    "section":      str,   # section heading
    "page_number":  int,   # page number in the source PDF
    "topic":        str,   # coarse topic tag derived from heading text
    "source_path":  str,   # absolute path to the source PDF
  }

Topic tagging uses a keyword lookup against common physiotherapy domains.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

# ── Topic keyword map ────────────────────────────────────────────────────────
# Maps a topic label to a list of keywords (case-insensitive substring match).
# Ordered from most specific to most general.
_TOPIC_MAP: Dict[str, List[str]] = {
    "Rotator Cuff Pathology": ["rotator cuff", "supraspinatus", "infraspinatus", "teres minor", "subscapularis"],
    "Shoulder Impingement": ["impingement", "neer", "hawkins"],
    "Shoulder Instability": ["instability", "bankart", "dislocation", "labrum"],
    "Frozen Shoulder": ["frozen shoulder", "adhesive capsulitis", "capsulitis"],
    "Knee Ligament": ["acl", "pcl", "mcl", "lcl", "cruciate", "collateral", "lachman", "pivot shift"],
    "Patellofemoral Syndrome": ["patellofemoral", "patella", "chondromalacia"],
    "Meniscus": ["meniscus", "meniscal", "mcmurray", "apley"],
    "Lumbar Spine": ["lumbar", "disc herniation", "sciatica", "radiculopathy", "spondylosis", "cauda equina"],
    "Cervical Spine": ["cervical", "neck", "cervicogenic", "myelopathy"],
    "Hip": ["hip", "trochanteric", "femoroacetabular", "fai", "ober", "thomas test"],
    "Ankle & Foot": ["ankle", "achilles", "plantar fascia", "inversion sprain"],
    "Neurological Physiotherapy": ["stroke", "hemiplegia", "parkinson", "multiple sclerosis", "spinal cord"],
    "Electrotherapy": ["ultrasound", "tens", "interferential", "laser therapy", "electrotherapy"],
    "Exercise Therapy": ["exercise", "strengthening", "stretching", "rehabilitation protocol", "functional"],
    "Clinical Examination": ["clinical examination", "special test", "orthopaedic test", "diagnosis"],
    "General Physiotherapy": [],   # fallback
}


def _tag_topic(text: str) -> str:
    """Return the best-matching topic label for a chunk of text."""
    lower = text.lower()
    for topic, keywords in _TOPIC_MAP.items():
        if any(kw in lower for kw in keywords):
            return topic
    return "General Physiotherapy"


def _clean_heading(heading: str) -> str:
    """Strip leading numbering and extra whitespace from a heading string."""
    heading = re.sub(r"^\s*\d+(?:\.\d+)*\s*", "", heading)
    return heading.strip()


def enrich_chunks(chunks: List[dict]) -> List[dict]:
    """
    Add standardised metadata fields to each chunk dict produced by chunking_engine.

    Mutates each dict in place and returns the same list for convenience.
    """
    for chunk in chunks:
        chunk.setdefault("book", chunk.pop("book_title", "Unknown"))
        chunk.setdefault("author", "Unknown")
        chunk["chapter"] = _clean_heading(chunk.get("chapter", ""))
        chunk["section"] = _clean_heading(chunk.get("section", ""))
        chunk["topic"] = _tag_topic(
            (chunk.get("chapter", "") + " " + chunk.get("section", "") + " " + chunk.get("text", ""))
        )
    return chunks


def build_metadata_record(chunk: dict) -> dict:
    """
    Return a flat metadata dict for storage in the FAISS docstore.
    Only metadata fields are included — the full text is stored separately.
    """
    source_path = chunk.get("source_path", "")
    page_number = chunk.get("page_number", 0)
    chunk_index = chunk.get("chunk_index", 0)
    return {
        "book": chunk.get("book", "Unknown"),
        "author": chunk.get("author", "Unknown"),
        "chapter": chunk.get("chapter", ""),
        "section": chunk.get("section", ""),
        "topic": chunk.get("topic", "General Physiotherapy"),
        "source_path": source_path,
        "page_number": page_number,
        "chunk_index": chunk_index,
        "chunk_id": f"{source_path}#{page_number}#{chunk_index}",
    }
