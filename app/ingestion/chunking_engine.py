"""
app/ingestion/chunking_engine.py

Semantic chunking of physiotherapy PDF text.

Strategy:
  1. Detect chapter and section headings using regex patterns common in
     medical/physiotherapy textbooks (e.g. "CHAPTER 3", "3.2 Rotator Cuff").
  2. Group consecutive pages into heading-delimited sections.
  3. Within each section, split into chunks of 400–700 tokens with 100-token overlap.
  4. Never split a heading from its immediately following body text.

Output: list of chunk dicts containing the text and inherited metadata.
"""

from __future__ import annotations

import re
from typing import List, Optional

import tiktoken

# Tokeniser matching Azure OAI cl100k_base models (GPT-4, text-embedding-3-*)
_ENCODER = tiktoken.get_encoding("cl100k_base")

# Heading patterns ordered from most specific to least specific
_HEADING_PATTERNS = [
    # "CHAPTER 3 – Shoulder", "Chapter Three – ..."
    re.compile(r"^\s*(?:CHAPTER|Chapter)\s+\w+[\s\-–:]+(.+)$", re.MULTILINE),
    # "3.2 Rotator Cuff Pathology" / "3.2.1 Impingement"
    re.compile(r"^\s*(\d+(?:\.\d+){1,3})\s+([A-Z][^\n]{3,80})$", re.MULTILINE),
    # All-caps section titles: "IMPINGEMENT SYNDROME"
    re.compile(r"^\s*([A-Z][A-Z\s\-]{4,60})$", re.MULTILINE),
]

# Target chunk size in tokens
_TARGET_MIN = 400
_TARGET_MAX = 700
_OVERLAP = 100


def _count_tokens(text: str) -> int:
    return len(_ENCODER.encode(text))


def _split_into_token_chunks(text: str, heading: Optional[str]) -> List[str]:
    """
    Split a block of text into overlapping chunks within [_TARGET_MIN, _TARGET_MAX] tokens.
    The heading (if any) is prepended to every chunk for context continuity.
    """
    prefix = f"{heading}\n\n" if heading else ""
    prefix_tokens = _count_tokens(prefix)
    available = _TARGET_MAX - prefix_tokens

    words = text.split()
    chunks: List[str] = []
    current_words: List[str] = []
    current_tokens = 0

    for word in words:
        word_tokens = _count_tokens(word + " ")
        if current_tokens + word_tokens > available and current_tokens >= _TARGET_MIN:
            chunk_text = prefix + " ".join(current_words)
            chunks.append(chunk_text)
            # Retain last _OVERLAP tokens worth of words as overlap
            overlap_words: List[str] = []
            overlap_tokens = 0
            for w in reversed(current_words):
                wt = _count_tokens(w + " ")
                if overlap_tokens + wt > _OVERLAP:
                    break
                overlap_words.insert(0, w)
                overlap_tokens += wt
            current_words = overlap_words
            current_tokens = overlap_tokens

        current_words.append(word)
        current_tokens += word_tokens

    if current_words:
        chunk_text = prefix + " ".join(current_words)
        chunks.append(chunk_text)

    return chunks


def _detect_section_heading(text: str) -> Optional[str]:
    """Return the first heading found in a text block, or None."""
    for pattern in _HEADING_PATTERNS:
        match = pattern.search(text)
        if match:
            # Return the full matched line (strip leading whitespace)
            return match.group(0).strip()
    return None


def chunk_pages(
    pages: List[dict],
    book_title: str = "",
    author: str = "",
) -> List[dict]:
    """
    Convert a list of pages (from pdf_loader.load_pdf) into semantic chunks.

    Each output chunk dict contains:
        text, page_number, source_path, book_title, author,
        chapter, section, chunk_index (within this document)
    """
    chunks: List[dict] = []
    current_chapter: str = ""
    current_section: str = ""
    chunk_index = 0

    for page in pages:
        page_text: str = page["text"]
        page_number: int = page["page_number"]
        source_path: str = page["source_path"]

        # Detect any headings on this page to update chapter/section tracking
        heading = _detect_section_heading(page_text)
        if heading:
            heading_upper = heading.upper()
            if "CHAPTER" in heading_upper or re.match(r"^\d+\s+[A-Z]", heading):
                current_chapter = heading
                current_section = ""  # reset section when new chapter begins
            else:
                current_section = heading

        # Split the page text into token-sized chunks
        text_chunks = _split_into_token_chunks(
            page_text,
            heading=current_section or current_chapter or None,
        )

        for chunk_text in text_chunks:
            if not chunk_text.strip():
                continue
            chunks.append(
                {
                    "text": chunk_text,
                    "page_number": page_number,
                    "source_path": source_path,
                    "book_title": book_title,
                    "author": author,
                    "chapter": current_chapter,
                    "section": current_section,
                    "chunk_index": chunk_index,
                }
            )
            chunk_index += 1

    return chunks
