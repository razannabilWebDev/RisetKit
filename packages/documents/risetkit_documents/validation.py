"""Upload validation — file signature, MIME, extension and size.

Treats every uploaded file as untrusted. Never trusts the client-supplied
filename for storage.
"""

from __future__ import annotations

from dataclasses import dataclass

PDF_SIGNATURE = b"%PDF-"
ALLOWED_EXTENSIONS = frozenset({".pdf"})
ALLOWED_MIME_TYPES = frozenset({"application/pdf", "application/x-pdf"})


class UploadValidationError(ValueError):
    """Safe, non-sensitive upload rejection code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True, slots=True)
class ValidatedUpload:
    original_filename: str
    safe_filename: str
    content_type: str
    size_bytes: int
    sha256: str


def validate_upload(
    *,
    filename: str,
    content_type: str,
    data: bytes,
    max_bytes: int,
) -> ValidatedUpload:
    """Validate a PDF upload and return safe metadata.

    ``max_bytes`` is enforced before any parsing. The signature check prevents
    renamed non-PDF files from being treated as documents.
    """
    if not data:
        raise UploadValidationError("empty_file", "Uploaded file is empty")
    if len(data) > max_bytes:
        raise UploadValidationError("too_large", "Uploaded file exceeds the size limit")

    if not filename.strip() or "/" in filename or "\\" in filename or ".." in filename:
        raise UploadValidationError("invalid_filename", "Invalid filename")
    base = filename.strip()
    if not any(base.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise UploadValidationError("invalid_extension", "Only PDF files are accepted")

    normalised_type = content_type.split(";", 1)[0].strip().lower()
    if normalised_type not in ALLOWED_MIME_TYPES:
        raise UploadValidationError("invalid_mime_type", "Invalid PDF MIME type")
    if not data.startswith(PDF_SIGNATURE):
        raise UploadValidationError("invalid_signature", "File is not a PDF")

    import hashlib

    return ValidatedUpload(
        original_filename=base,
        safe_filename=_safe_filename(base),
        content_type=normalised_type,
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
    )


def _safe_filename(filename: str) -> str:
    """Keep a readable base name, discarding every non-alphanumeric character
    except a few safe separators. The storage key is assigned server-side."""
    cleaned = []
    for char in filename:
        if char.isalnum() or char in "-_. ":
            cleaned.append(char)
        else:
            cleaned.append("_")
    return "".join(cleaned).strip()[:200] or "document.pdf"
