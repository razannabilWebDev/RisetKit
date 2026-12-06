"""Document ingestion and evidence use cases.

Framework-free. Extraction and storage are injected as small protocols so
tests can use deterministic fakes and CI never needs a real PDF parser.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from risetkit_core.domain.document import (
    Document,
    DocumentChunk,
    DocumentPage,
    Evidence,
    EvidenceStatus,
    JobType,
    ResearchJob,
)
from risetkit_core.ports.repositories import (
    DocumentRepository,
    EvidenceRepository,
    JobRepository,
    ProjectRepository,
)


class TextExtractor(Protocol):
    """Injected PDF text extractor (PyMuPDF in production, fake in tests)."""

    def extract(self, data: bytes) -> list[DocumentPage]: ...


class DocumentReader(Protocol):
    """Injected reader for original PDF bytes."""

    def read(self, storage_key: str) -> bytes: ...


@dataclass(frozen=True, slots=True)
class IngestResult:
    """Output of a completed ingestion job."""

    document_id: UUID
    page_count: int
    chunk_count: int


class ProjectNotFoundError(LookupError):
    def __init__(self, project_id: UUID) -> None:
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


class DocumentNotFoundError(LookupError):
    def __init__(self, document_id: UUID) -> None:
        super().__init__(f"Document not found: {document_id}")
        self.document_id = document_id


class DocumentService:
    """Coordinate PDF upload → job → page-aware extraction → evidence."""

    def __init__(
        self,
        documents: DocumentRepository,
        jobs: JobRepository,
        projects: ProjectRepository,
    ) -> None:
        self._documents = documents
        self._jobs = jobs
        self._projects = projects

    def register_upload(self, document: Document) -> ResearchJob:
        """Persist a validated upload as a queued document + job."""
        if self._projects.get(document.project_id) is None:
            raise ProjectNotFoundError(document.project_id)
        saved = self._documents.add(document)
        job = ResearchJob(
            project_id=document.project_id,
            job_type=JobType.PDF_INGEST,
            input_json={"document_id": str(saved.id)},
        )
        return self._jobs.add(job)

    def process(
        self,
        job_id: UUID,
        *,
        extractor: TextExtractor,
        data_reader: DocumentReader,
    ) -> IngestResult:
        """Run one ingestion job. Deterministic: safe to retry on failure.

        ``extractor`` exposes ``extract(data) -> list[DocumentPage]``;
        ``data_reader`` exposes ``read(key) -> bytes``. Both are protocols in
        practice; typed as object to keep core free of infrastructure imports.
        """
        job = self._jobs.get(job_id)
        if job is None:
            raise LookupError(f"Job not found: {job_id}")
        document_id = UUID(str(job.input_json["document_id"]))
        document = self._documents.get(document_id)
        if document is None:
            raise DocumentNotFoundError(document_id)

        job.mark_running()
        self._jobs.save(job)
        document.mark_processing()
        self._documents.save(document)

        try:
            data = data_reader.read(document.storage_key)
            pages = extractor.extract(data)
            from risetkit_documents.extraction import chunk_pages

            chunks = chunk_pages(pages)
            self._documents.save_pages_and_chunks(document.id, pages, chunks)
            document.mark_ready(len(pages))
            self._documents.save(document)
            result = IngestResult(
                document_id=document.id,
                page_count=len(pages),
                chunk_count=len(chunks),
            )
            job.mark_succeeded(
                {
                    "document_id": str(document.id),
                    "page_count": result.page_count,
                    "chunk_count": result.chunk_count,
                }
            )
            self._jobs.save(job)
            return result
        except Exception as exc:
            code = getattr(exc, "code", "ingestion_failed")
            document.mark_failed(str(code))
            self._documents.save(document)
            job.mark_failed(str(code))
            self._jobs.save(job)
            raise

    def get_document(self, project_id: UUID, document_id: UUID) -> Document | None:
        return self._documents.get_for_project(project_id, document_id)

    def list_documents(
        self, project_id: UUID, limit: int = 20, offset: int = 0
    ) -> Sequence[Document]:
        return self._documents.list_for_project(project_id, limit, offset)

    def list_pages(self, project_id: UUID, document_id: UUID) -> Sequence[DocumentPage]:
        document = self._documents.get_for_project(project_id, document_id)
        if document is None:
            raise DocumentNotFoundError(document_id)
        return self._documents.list_pages(document_id)

    def list_chunks(
        self, project_id: UUID, document_id: UUID
    ) -> Sequence[DocumentChunk]:
        document = self._documents.get_for_project(project_id, document_id)
        if document is None:
            raise DocumentNotFoundError(document_id)
        return self._documents.list_chunks(document_id)

    def delete_document(self, project_id: UUID, document_id: UUID) -> str | None:
        """Destructive. Returns the storage key so the caller removes the file."""
        document = self._documents.get_for_project(project_id, document_id)
        if document is None:
            return None
        self._documents.delete(document_id)
        return document.storage_key

    def get_job(self, project_id: UUID, job_id: UUID) -> ResearchJob | None:
        return self._jobs.get_for_project(project_id, job_id)


class EvidenceService:
    """Issue and validate server-owned evidence references."""

    def __init__(
        self, documents: DocumentRepository, evidence: EvidenceRepository
    ) -> None:
        self._documents = documents
        self._evidence = evidence

    def issue(
        self,
        project_id: UUID,
        document_id: UUID,
        chunk_id: UUID,
        quote: str,
        source_hash: str,
        status: EvidenceStatus = EvidenceStatus.VERIFIED,
    ) -> Evidence:
        """Create evidence only for a chunk that really exists in the project."""
        chunk = self._documents.get_chunk(document_id, chunk_id)
        if chunk is None:
            raise DocumentNotFoundError(chunk_id)
        document = self._documents.get_for_project(project_id, document_id)
        if document is None:
            raise DocumentNotFoundError(document_id)
        if quote not in chunk.text:
            raise ValueError("Evidence quote is not an exact excerpt of the source")
        evidence = Evidence(
            project_id=project_id,
            document_id=document_id,
            chunk_id=chunk_id,
            page_number=chunk.page_number,
            quote=quote,
            source_hash=source_hash,
            status=status,
        )
        return self._evidence.add(evidence)

    def validate(
        self, project_id: UUID, evidence_ids: Sequence[UUID]
    ) -> tuple[list[Evidence], list[UUID]]:
        """Split model-supplied IDs into trusted and rejected.

        Model-generated IDs are untrusted: only IDs resolvable inside this
        project are accepted. This is the server-side guard against invented
        evidence.
        """
        trusted: list[Evidence] = []
        rejected: list[UUID] = []
        for evidence_id in evidence_ids:
            item = self._evidence.get_for_project(project_id, evidence_id)
            if item is None:
                rejected.append(evidence_id)
            else:
                trusted.append(item)
        return trusted, rejected
