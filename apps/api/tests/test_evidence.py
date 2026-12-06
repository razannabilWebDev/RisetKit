"""Application-level tests for ingestion jobs and evidence validation."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID, uuid4

from risetkit_core.application import DocumentService, EvidenceService
from risetkit_core.domain.document import (
    Document,
    DocumentChunk,
    DocumentPage,
    DocumentStatus,
    Evidence,
    EvidenceStatus,
    ResearchJob,
)
from risetkit_core.domain.project import ResearchProject
from risetkit_core.ports.repositories import (
    DocumentRepository,
    EvidenceRepository,
    JobRepository,
    ProjectRepository,
)


class FakeProjects(ProjectRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, ResearchProject] = {}

    def add(self, project: ResearchProject) -> ResearchProject:
        self.items[project.id] = project
        return project

    def get(self, project_id: UUID) -> ResearchProject | None:
        return self.items.get(project_id)

    def list(self, limit: int, offset: int) -> Sequence[ResearchProject]:
        return list(self.items.values())[offset : offset + limit]

    def update(self, project: ResearchProject) -> ResearchProject:
        self.items[project.id] = project
        return project

    def delete(self, project_id: UUID) -> bool:
        return self.items.pop(project_id, None) is not None


class FakeDocuments(DocumentRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, Document] = {}
        self.pages: dict[UUID, list[DocumentPage]] = {}
        self.chunks: dict[UUID, list[DocumentChunk]] = {}

    def add(self, document: Document) -> Document:
        self.items[document.id] = document
        return document

    def save(self, document: Document) -> Document:
        self.items[document.id] = document
        return document

    def get(self, document_id: UUID) -> Document | None:
        return self.items.get(document_id)

    def get_for_project(self, project_id: UUID, document_id: UUID) -> Document | None:
        doc = self.items.get(document_id)
        return doc if doc and doc.project_id == project_id else None

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Document]:
        return [d for d in self.items.values() if d.project_id == project_id][
            offset : offset + limit
        ]

    def save_pages_and_chunks(
        self,
        document_id: UUID,
        pages: Sequence[DocumentPage],
        chunks: Sequence[DocumentChunk],
    ) -> None:
        self.pages[document_id] = list(pages)
        self.chunks[document_id] = list(chunks)

    def list_pages(self, document_id: UUID) -> Sequence[DocumentPage]:
        return self.pages.get(document_id, [])

    def list_chunks(self, document_id: UUID) -> Sequence[DocumentChunk]:
        return self.chunks.get(document_id, [])

    def get_chunk(self, document_id: UUID, chunk_id: UUID) -> DocumentChunk | None:
        return next(
            (c for c in self.chunks.get(document_id, []) if c.id == chunk_id), None
        )

    def delete(self, document_id: UUID) -> Document | None:
        doc = self.items.pop(document_id, None)
        self.pages.pop(document_id, None)
        self.chunks.pop(document_id, None)
        return doc


class FakeJobs(JobRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, ResearchJob] = {}

    def add(self, job: ResearchJob) -> ResearchJob:
        self.items[job.id] = job
        return job

    def save(self, job: ResearchJob) -> ResearchJob:
        self.items[job.id] = job
        return job

    def get(self, job_id: UUID) -> ResearchJob | None:
        return self.items.get(job_id)

    def get_for_project(self, project_id: UUID, job_id: UUID) -> ResearchJob | None:
        job = self.items.get(job_id)
        return job if job and job.project_id == project_id else None


class FakeEvidence(EvidenceRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, Evidence] = {}

    def add(self, evidence: Evidence) -> Evidence:
        self.items[evidence.id] = evidence
        return evidence

    def get_for_project(self, project_id: UUID, evidence_id: UUID) -> Evidence | None:
        item = self.items.get(evidence_id)
        return item if item and item.project_id == project_id else None


class FakeExtractor:
    def __init__(self, pages: list[DocumentPage] | None = None) -> None:
        self.pages = pages or [
            DocumentPage(page_number=1, text="Direct lookup result.")
        ]

    def extract(self, data: bytes) -> list[DocumentPage]:
        return self.pages


class FakeReader:
    def read(self, storage_key: str) -> bytes:
        return b"%PDF-fake"


def _document(project_id: UUID, storage_key: str = "key/doc.pdf") -> Document:
    return Document(
        project_id=project_id,
        original_filename="doc.pdf",
        storage_key=storage_key,
        sha256="a" * 64,
        mime_type="application/pdf",
        size_bytes=100,
    )


def test_upload_registers_job_and_process_marks_ready() -> None:
    projects, documents, jobs = FakeProjects(), FakeDocuments(), FakeJobs()
    project = ResearchProject(name="P")
    projects.add(project)

    service = DocumentService(documents, jobs, projects)
    document = _document(project.id)
    document.id = uuid4()
    job = service.register_upload(document)
    assert job.status.value == "queued"
    assert documents.get(document.id) is not None

    result = service.process(
        job.id, extractor=FakeExtractor(), data_reader=FakeReader()
    )
    assert result.page_count == 1
    assert result.chunk_count == 1
    assert documents.get(document.id).status == DocumentStatus.READY
    assert jobs.get(job.id).status.value == "succeeded"


def test_failed_extraction_marks_failed_not_ready() -> None:
    from risetkit_documents.extraction import ExtractionError

    projects, documents, jobs = FakeProjects(), FakeDocuments(), FakeJobs()
    project = ResearchProject(name="P")
    projects.add(project)
    service = DocumentService(documents, jobs, projects)
    document = _document(project.id)
    document.id = uuid4()
    job = service.register_upload(document)

    class FailingExtractor:
        def extract(self, data: bytes) -> list[DocumentPage]:
            raise ExtractionError("empty_extraction", "no text")

    import pytest

    with pytest.raises(ExtractionError):
        service.process(job.id, extractor=FailingExtractor(), data_reader=FakeReader())
    assert documents.get(document.id).status == DocumentStatus.FAILED
    assert documents.get(document.id).error_code == "empty_extraction"
    assert jobs.get(job.id).status.value == "failed"


def test_evidence_is_server_issued_and_validated_by_scope() -> None:
    projects, documents, jobs = FakeProjects(), FakeDocuments(), FakeJobs()
    project = ResearchProject(name="P")
    projects.add(project)
    service = DocumentService(documents, jobs, projects)
    document = _document(project.id)
    document.id = uuid4()
    job = service.register_upload(document)
    service.process(job.id, extractor=FakeExtractor(), data_reader=FakeReader())

    chunk = documents.list_chunks(document.id)[0]
    evidence_service = EvidenceService(documents, FakeEvidence())
    issued = evidence_service.issue(
        project.id,
        document.id,
        chunk.id,
        "Direct lookup result.",
        "a" * 64,
    )
    assert issued.status == EvidenceStatus.VERIFIED
    assert issued.page_number == 1

    trusted, rejected = evidence_service.validate(project.id, [issued.id, uuid4()])
    assert [e.id for e in trusted] == [issued.id]
    assert len(rejected) == 1

    # Same evidence ID is untrusted from another project.
    other = ResearchProject(name="Other")
    trusted_other, rejected_other = evidence_service.validate(other.id, [issued.id])
    assert trusted_other == []
    assert rejected_other == [issued.id]


def test_evidence_rejects_fabricated_quote() -> None:
    projects, documents, jobs = FakeProjects(), FakeDocuments(), FakeJobs()
    project = ResearchProject(name="P")
    projects.add(project)
    service = DocumentService(documents, jobs, projects)
    document = _document(project.id)
    document.id = uuid4()
    job = service.register_upload(document)
    service.process(job.id, extractor=FakeExtractor(), data_reader=FakeReader())
    chunk = documents.list_chunks(document.id)[0]

    import pytest

    with pytest.raises(ValueError, match="exact excerpt"):
        EvidenceService(documents, FakeEvidence()).issue(
            project.id, document.id, chunk.id, "fabricated quote", "a" * 64
        )
