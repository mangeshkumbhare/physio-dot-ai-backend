"""
app/ingestion/pdf_loader.py

Loads a PDF file page by page and returns a list of page dicts:
  {
    "page_number": int,
    "text": str,
    "source_path": str,
  }

Primary extraction engine: PyMuPDF (fitz) — fast and accurate for text-based PDFs.
Fallback: pdfplumber — handles some complex layouts that PyMuPDF misses.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def load_pdf(pdf_path: str | Path) -> List[dict]:
    """
    Extract text from every page of a PDF.

    Returns a list of page dicts with keys:
        page_number (1-based), text (str), source_path (str)

    Raises:
        FileNotFoundError: if the PDF does not exist.
        ValueError: if no text could be extracted from any page.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    pages = _extract_with_pymupdf(pdf_path)

    # If PyMuPDF extracted very little text (e.g. scanned PDF), try pdfplumber
    total_chars = sum(len(p["text"]) for p in pages)
    if total_chars < 500:
        logger.warning(
            "PyMuPDF extracted only %d chars from %s — trying pdfplumber.",
            total_chars,
            pdf_path.name,
        )
        pages = _extract_with_pdfplumber(pdf_path)

    non_empty = [p for p in pages if p["text"].strip()]
    if not non_empty:
        raise ValueError(
            f"No extractable text found in PDF: {pdf_path.name}. "
            "The file may be a scanned image PDF requiring OCR."
        )

    logger.info("Loaded %d pages with text from '%s'.", len(non_empty), pdf_path.name)
    return non_empty


def _extract_with_pymupdf(pdf_path: Path) -> List[dict]:
    """Extract text using PyMuPDF (fitz)."""
    import fitz  # PyMuPDF

    pages = []
    doc = fitz.open(str(pdf_path))
    try:
        for page_index in range(len(doc)):
            page = doc[page_index]
            text = page.get_text("text")  # plain text extraction
            pages.append(
                {
                    "page_number": page_index + 1,
                    "text": text,
                    "source_path": str(pdf_path),
                }
            )
    finally:
        doc.close()
    return pages


def _extract_with_pdfplumber(pdf_path: Path) -> List[dict]:
    """Extract text using pdfplumber as a fallback."""
    import pdfplumber

    pages = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for page_index, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            pages.append(
                {
                    "page_number": page_index + 1,
                    "text": text,
                    "source_path": str(pdf_path),
                }
            )
    return pages
