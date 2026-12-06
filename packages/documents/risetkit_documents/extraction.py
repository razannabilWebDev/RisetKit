"""Page-aware text extraction and bounded chunking.

PyMuPDF is imported lazily so domain/chunking tests do not require the native
library. An empty extraction is never reported as a successful parse.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from risetkit_core.domain.document import DocumentChunk, DocumentPage


class ExtractionError(ValueError):
    """Safe extraction failure code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def extract_pages(data: bytes) -> list[DocumentPage]:
    """Extract text per page using PyMuPDF, preserving page boundaries."""
    try:
        import pymupdf
    except ImportError as exc:  # pragma: no cover - dependency declared in pyproject
        raise ExtractionError("parser_unavailable", "PDF parser unavailable") from exc

    try:
        document = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise ExtractionError("parse_failed", "PDF could not be parsed") from exc

    pages: list[DocumentPage] = []
    try:
        for index, page in enumerate(document, start=1):
            text = normalise_whitespace(page.get_text("text"))
            pages.append(DocumentPage(page_number=index, text=text))
    finally:
        document.close()

    if not pages or not any(page.text for page in pages):
        raise ExtractionError(
            "empty_extraction",
            "No extractable text found; scanned PDFs require OCR (not in MVP)",
        )
    return pages


def normalise_whitespace(text: str) -> str:
    """Collapse whitespace but keep line breaks between blocks readable."""
    lines = [re.sub(r"[ \t\f\v]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def chunk_pages(
    pages: Sequence[DocumentPage], max_chars: int = 1200, overlap: int = 120
) -> list[DocumentChunk]:
    """Split each page into bounded chunks with exact character offsets.

    Offsets are relative to the page's extracted text. Overlap preserves
    context across chunk boundaries without duplicating whole pages.
    """
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be smaller than max_chars")

    chunks: list[DocumentChunk] = []
    for page in pages:
        text = page.text
        if not text:
            continue
        start = 0
        index = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            piece = text[start:end]
            if not piece.strip():
                break
            chunks.append(
                DocumentChunk(
                    page_number=page.page_number,
                    chunk_index=index,
                    text=piece,
                    char_start=start,
                    char_end=end,
                )
            )
            if end == len(text):
                break
            start = max(end - overlap, start + 1)
            index += 1
    return chunks
