"""Document, page-aware chunk and evidence domain entities.

Pure Python. No PyMuPDF, no ORM, no HTTP framework. Missing metadata stays
missing. Jobs and statuses are value objects shared by API and future CLI.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4


class DocumentStatus(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(StrEnum):
    PDF_INGEST = "pdf_ingest"
    MATRIX_EXTRACT = "matrix_extract"


class EvidenceStatus(StrEnum):
    VERIFIED = "verified"
    PARTIALLY_VERIFIED = "partially_verified"
    UNVERIFIED = "unverified"


@dataclass(slots=True)
class DocumentPage:
    """One extracted page. ``page_number`` is 1-based for user display."""

    page_number: int
    text: str
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if self.page_number < 1:
            raise ValueError("page_number must be >= 1")


@dataclass(slots=True)
class DocumentChunk:
    """A bounded passage of text tied to a page and character offsets."""

    page_number: int
    chunk_index: int
    text: str
    char_start: int
    char_end: int
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if self.page_number < 1:
            raise ValueError("page_number must be >= 1")
        if self.char_start < 0 or self.char_end <= self.char_start:
            raise ValueError("invalid chunk offsets")
        if not self.text.strip():
            raise ValueError("chunk text must not be empty")


@dataclass(slots=True)
class Document:
    """An uploaded PDF and its processing state."""

    project_id: UUID
    original_filename: str
    storage_key: str
    sha256: str
    mime_type: str
    size_bytes: int
    status: DocumentStatus = DocumentStatus.QUEUED
    paper_id: UUID | None = None
    page_count: int | None = None
    error_code: str | None = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def mark_processing(self) -> None:
        self.status = DocumentStatus.PROCESSING
        self.touch()

    def mark_ready(self, page_count: int) -> None:
        if page_count < 1:
            raise ValueError("A document with no pages cannot be ready")
        self.status = DocumentStatus.READY
        self.page_count = page_count
        self.error_code = None
        self.touch()

    def mark_failed(self, error_code: str) -> None:
        self.status = DocumentStatus.FAILED
        self.error_code = error_code
        self.touch()

    def touch(self) -> None:
        self.updated_at = datetime.now(UTC)


@dataclass(slots=True)
class Evidence:
    """Server-issued, project-scoped reference to an exact source passage."""

    project_id: UUID
    document_id: UUID
    chunk_id: UUID
    page_number: int
    quote: str
    source_hash: str
    status: EvidenceStatus = EvidenceStatus.VERIFIED
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not self.quote.strip():
            raise ValueError("Evidence quote must not be empty")
        if self.page_number < 1:
            raise ValueError("page_number must be >= 1")


@dataclass(slots=True)
class ResearchJob:
    """A long-running unit of work with bounded, observable states."""

    project_id: UUID
    job_type: JobType
    input_json: dict[str, object] = field(default_factory=dict)
    status: JobStatus = JobStatus.QUEUED
    result_json: dict[str, object] | None = None
    error_code: str | None = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def mark_running(self) -> None:
        self.status = JobStatus.RUNNING
        self.touch()

    def mark_succeeded(self, result: dict[str, object]) -> None:
        self.status = JobStatus.SUCCEEDED
        self.result_json = result
        self.error_code = None
        self.touch()

    def mark_failed(self, error_code: str) -> None:
        self.status = JobStatus.FAILED
        self.error_code = error_code
        self.touch()

    def touch(self) -> None:
        self.updated_at = datetime.now(UTC)
