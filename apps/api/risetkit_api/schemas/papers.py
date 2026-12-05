"""Paper search and save API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator
from risetkit_core.domain.paper import DOI


class PaperSearchResult(BaseModel):
    """One result returned by ``/literature/search``.

    Mirrors ``PaperMetadata`` but as a transport DTO. Missing metadata stays
    ``null``. The client must send this shape back to save the paper.
    """

    title: str
    source: str
    source_id: str
    doi: str | None = None
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    venue: str | None = None
    abstract: str | None = None
    source_url: str | None = None
    retrieved_at: datetime
    metadata_completeness: float = Field(ge=0, le=1)

    @field_validator("doi")
    @classmethod
    def _normalise_doi(cls, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            return str(DOI(value))
        except ValueError:
            return None


class SearchResponse(BaseModel):
    results: list[PaperSearchResult]
    total: int | None
    page: int
    per_page: int
    source: str


class PaperSaveIn(BaseModel):
    """Client-supplied metadata to save into a project.

    This is untrusted input: the service re-validates it via ``PaperMetadata``.
    """

    title: str = Field(min_length=1)
    source: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    doi: str | None = None
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    venue: str | None = None
    abstract: str | None = None
    source_url: str | None = None
    retrieved_at: datetime | None = None
    notes: str = ""

    @field_validator("doi")
    @classmethod
    def _normalise_doi(cls, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            return str(DOI(value))
        except ValueError:
            return None


class PaperOut(BaseModel):
    id: UUID
    title: str
    source: str
    source_id: str
    doi: str | None
    authors: list[str]
    year: int | None
    venue: str | None
    abstract: str | None
    source_url: str | None
    retrieved_at: datetime
    metadata_completeness: float


class PaperSaveOut(BaseModel):
    paper: PaperOut
    created: bool
    duplicate: bool
