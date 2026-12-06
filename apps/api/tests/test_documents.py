"""Unit tests for upload validation, extraction and chunking."""

from __future__ import annotations

import pytest
from risetkit_core.domain.document import DocumentPage
from risetkit_documents import (
    UploadValidationError,
    chunk_pages,
    extract_pages,
    validate_upload,
)


def _pdf_bytes(pages: list[str]) -> bytes:
    import pymupdf

    document = pymupdf.open()
    for text in pages:
        page = document.new_page()
        page.insert_text((72, 72), text)
    data = document.tobytes()
    document.close()
    return data


def test_validate_upload_accepts_pdf() -> None:
    data = _pdf_bytes(["Hello"])
    result = validate_upload(
        filename="my paper.pdf",
        content_type="application/pdf",
        data=data,
        max_bytes=10 * 1024 * 1024,
    )
    assert result.safe_filename == "my paper.pdf"
    assert result.size_bytes == len(data)
    assert len(result.sha256) == 64


@pytest.mark.parametrize(
    ("filename", "content_type", "data", "expected"),
    [
        ("note.txt", "application/pdf", b"%PDF-1.4", "invalid_extension"),
        ("paper.pdf", "text/plain", b"%PDF-1.4", "invalid_mime_type"),
        ("paper.pdf", "application/pdf", b"not a pdf", "invalid_signature"),
        ("paper.pdf", "application/pdf", b"", "empty_file"),
        ("../../etc/passwd.pdf", "application/pdf", b"%PDF-1.4", "invalid_filename"),
    ],
)
def test_validate_upload_rejects_untrusted_input(
    filename: str, content_type: str, data: bytes, expected: str
) -> None:
    with pytest.raises(UploadValidationError) as exc:
        validate_upload(
            filename=filename,
            content_type=content_type,
            data=data,
            max_bytes=1024,
        )
    assert exc.value.code == expected


def test_validate_upload_enforces_size_limit() -> None:
    with pytest.raises(UploadValidationError) as exc:
        validate_upload(
            filename="big.pdf",
            content_type="application/pdf",
            data=b"%PDF-" + b"x" * 100,
            max_bytes=10,
        )
    assert exc.value.code == "too_large"


def test_extract_pages_keeps_page_numbers() -> None:
    pages = extract_pages(_pdf_bytes(["First page text", "Second page text"]))
    assert [p.page_number for p in pages] == [1, 2]
    assert "First page text" in pages[0].text
    assert "Second page text" in pages[1].text


def test_empty_pdf_is_not_a_successful_parse() -> None:
    import pymupdf

    document = pymupdf.open()
    document.new_page()
    data = document.tobytes()
    document.close()
    with pytest.raises(Exception) as exc:
        extract_pages(data)
    assert getattr(exc.value, "code", None) == "empty_extraction"


def test_chunking_preserves_offsets_and_page_scope() -> None:
    pages = [
        DocumentPage(page_number=1, text="A" * 100),
        DocumentPage(page_number=2, text="B" * 50),
    ]
    chunks = chunk_pages(pages, max_chars=40, overlap=10)
    assert chunks
    assert {c.page_number for c in chunks} == {1, 2}
    for chunk in chunks:
        assert chunk.char_end - chunk.char_start == len(chunk.text)
        assert 0 <= chunk.char_start < chunk.char_end
    assert max(c.char_end for c in chunks) <= 100


def test_chunking_skips_empty_pages() -> None:
    pages = [
        DocumentPage(page_number=1, text=""),
        DocumentPage(page_number=2, text="X"),
    ]
    assert len(chunk_pages(pages)) == 1
