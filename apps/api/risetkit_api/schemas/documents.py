"""Document, page, chunk and job transport schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field
from risetkit_core.domain.document import (
    DocumentStatus,
    EvidenceStatus,
    JobStatus,
)


class DocumentOut(BaseModel):
    id: UUID
    project_id: UUID
    paper_id: UUID | None
    original_filename: str
    sha256: str
    mime_type: str
    size_bytes: int
    status: DocumentStatus
    page_count: int | None
    error_code: str | None
    created_at: datetime
    updated_at: datetime


class DocumentUploadOut(BaseModel):
    document: DocumentOut
    job_id: UUID


class DocumentPageOut(BaseModel):
    id: UUID
    page_number: int
    text: str


class DocumentChunkOut(BaseModel):
    id: UUID
    page_number: int
    chunk_index: int
    text: str
    char_start: int
    char_end: int


class JobOut(BaseModel):
    id: UUID
    project_id: UUID
    job_type: str
    status: JobStatus
    result_json: dict[str, object] | None
    error_code: str | None
    created_at: datetime
    updated_at: datetime


class EvidenceOut(BaseModel):
    id: UUID
    project_id: UUID
    document_id: UUID
    chunk_id: UUID
    page_number: int
    quote: str
    source_hash: str
    status: EvidenceStatus


class EvidenceIssueIn(BaseModel):
    document_id: UUID
    chunk_id: UUID
    quote: str = Field(min_length=1)
    source_hash: str = Field(min_length=1)
