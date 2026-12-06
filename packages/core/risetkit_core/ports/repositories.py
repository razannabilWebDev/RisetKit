"""Repository ports implemented by SQLAlchemy infrastructure.

Core and application services depend on these abstractions, never on ORM
classes. Project scoping is enforced at this boundary.
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from risetkit_core.domain.answer import ResearchAnswer
from risetkit_core.domain.document import (
    Document,
    DocumentChunk,
    DocumentPage,
    Evidence,
    ResearchJob,
)
from risetkit_core.domain.matrix import LiteratureMatrix
from risetkit_core.domain.paper import Paper, PaperMetadata
from risetkit_core.domain.project import ResearchProject


class ProjectRepository:
    """Persistence port for research projects."""

    def add(self, project: ResearchProject) -> ResearchProject:
        raise NotImplementedError

    def get(self, project_id: UUID) -> ResearchProject | None:
        raise NotImplementedError

    def list(self, limit: int, offset: int) -> Sequence[ResearchProject]:
        raise NotImplementedError

    def update(self, project: ResearchProject) -> ResearchProject:
        raise NotImplementedError

    def delete(self, project_id: UUID) -> bool:
        raise NotImplementedError


class PaperRepository:
    """Persistence port for papers saved into a project."""

    def add(self, paper: Paper, project_id: UUID, notes: str = "") -> Paper:
        raise NotImplementedError

    def get_for_project(self, project_id: UUID, paper_id: UUID) -> Paper | None:
        raise NotImplementedError

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Paper]:
        raise NotImplementedError

    def delete_from_project(self, project_id: UUID, paper_id: UUID) -> bool:
        raise NotImplementedError

    def find_duplicate(self, project_id: UUID, metadata: PaperMetadata) -> Paper | None:
        raise NotImplementedError


class DocumentRepository:
    """Persistence port for documents, pages, chunks and evidence."""

    def add(self, document: Document) -> Document:
        raise NotImplementedError

    def get(self, document_id: UUID) -> Document | None:
        raise NotImplementedError

    def get_for_project(self, project_id: UUID, document_id: UUID) -> Document | None:
        raise NotImplementedError

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Document]:
        raise NotImplementedError

    def save_pages_and_chunks(
        self,
        document_id: UUID,
        pages: Sequence[DocumentPage],
        chunks: Sequence[DocumentChunk],
    ) -> None:
        raise NotImplementedError

    def list_pages(self, document_id: UUID) -> Sequence[DocumentPage]:
        raise NotImplementedError

    def list_chunks(self, document_id: UUID) -> Sequence[DocumentChunk]:
        raise NotImplementedError

    def get_chunk(self, document_id: UUID, chunk_id: UUID) -> DocumentChunk | None:
        raise NotImplementedError

    def save(self, document: Document) -> Document:
        raise NotImplementedError

    def delete(self, document_id: UUID) -> Document | None:
        raise NotImplementedError


class JobRepository:
    """Persistence port for research jobs."""

    def add(self, job: ResearchJob) -> ResearchJob:
        raise NotImplementedError

    def get(self, job_id: UUID) -> ResearchJob | None:
        raise NotImplementedError

    def get_for_project(self, project_id: UUID, job_id: UUID) -> ResearchJob | None:
        raise NotImplementedError

    def save(self, job: ResearchJob) -> ResearchJob:
        raise NotImplementedError


class EvidenceRepository:
    """Server-issued evidence references, scoped to a project."""

    def add(self, evidence: Evidence) -> Evidence:
        raise NotImplementedError

    def get_for_project(self, project_id: UUID, evidence_id: UUID) -> Evidence | None:
        raise NotImplementedError

    def list_for_project(self, project_id: UUID) -> Sequence[Evidence]:
        raise NotImplementedError


class AnswerRepository:
    """Audit trail of generated answers."""

    def add(self, answer: ResearchAnswer, question: str) -> ResearchAnswer:
        raise NotImplementedError


class MatrixRepository:
    """Persistence port for editable literature matrices."""

    def add(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        raise NotImplementedError

    def get_for_project(
        self, project_id: UUID, matrix_id: UUID
    ) -> LiteratureMatrix | None:
        raise NotImplementedError

    def save(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        raise NotImplementedError
