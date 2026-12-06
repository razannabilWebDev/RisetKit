"""Document upload, status, pages, chunks and deletion.

MVP processes the queued job synchronously inside the upload request so the UI
can show a terminal status immediately. The job record still exposes
queued/running/succeeded/failed for the same contract a future worker will use
(ARCHITECTURE §10). No second implementation is needed when a worker is added.
"""

from __future__ import annotations

from contextlib import suppress
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from risetkit_core.application import DocumentService, EvidenceService
from risetkit_core.application.documents import (
    DocumentNotFoundError,
    ProjectNotFoundError,
    TextExtractor,
)
from risetkit_core.config import get_settings
from risetkit_core.domain.document import Document
from risetkit_documents import (
    LocalDocumentStore,
    UploadValidationError,
    validate_upload,
)

from risetkit_api.dependencies import (
    get_document_service,
    get_document_store,
    get_evidence_service,
    get_extractor,
)
from risetkit_api.schemas.documents import (
    DocumentChunkOut,
    DocumentOut,
    DocumentPageOut,
    DocumentUploadOut,
    EvidenceIssueIn,
    EvidenceOut,
    JobOut,
)

router = APIRouter(tags=["documents"])


def _document_out(document: Document) -> DocumentOut:
    return DocumentOut(
        id=document.id,
        project_id=document.project_id,
        paper_id=document.paper_id,
        original_filename=document.original_filename,
        sha256=document.sha256,
        mime_type=document.mime_type,
        size_bytes=document.size_bytes,
        status=document.status,
        page_count=document.page_count,
        error_code=document.error_code,
        created_at=document.created_at,
        updated_at=document.updated_at,
    )


@router.post(
    "/projects/{project_id}/documents",
    response_model=DocumentUploadOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    project_id: UUID,
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
    store: LocalDocumentStore = Depends(get_document_store),
    extractor: TextExtractor = Depends(get_extractor),
) -> DocumentUploadOut:
    settings = get_settings()
    data = await file.read()
    try:
        validated = validate_upload(
            filename=file.filename or "",
            content_type=file.content_type or "",
            data=data,
            max_bytes=settings.max_upload_mb * 1024 * 1024,
        )
    except UploadValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.code) from exc

    from uuid import uuid4

    document_id = uuid4()
    storage_key = store.key_for(document_id, validated.safe_filename)
    document = Document(
        id=document_id,
        project_id=project_id,
        original_filename=validated.original_filename,
        storage_key=storage_key,
        sha256=validated.sha256,
        mime_type=validated.content_type,
        size_bytes=validated.size_bytes,
    )
    try:
        job = service.register_upload(document)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    store.write(storage_key, data)
    # Failed/empty extraction is recorded on the document/job; the upload
    # itself was accepted, so return the terminal failed state to the UI.
    with suppress(Exception):
        service.process(job.id, extractor=extractor, data_reader=store)

    final_job = service.get_job(project_id, job.id)
    final_document = service.get_document(project_id, document.id)
    assert final_document is not None and final_job is not None
    return DocumentUploadOut(
        document=_document_out(final_document),
        job_id=final_job.id,
    )


@router.get("/projects/{project_id}/documents", response_model=list[DocumentOut])
def list_documents(
    project_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentOut]:
    return [_document_out(d) for d in service.list_documents(project_id, limit, offset)]


@router.get("/documents/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: UUID,
    project_id: UUID = Query(...),
    service: DocumentService = Depends(get_document_service),
) -> DocumentOut:
    document = service.get_document(project_id, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return _document_out(document)


@router.get("/documents/{document_id}/pages", response_model=list[DocumentPageOut])
def get_pages(
    document_id: UUID,
    project_id: UUID = Query(...),
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentPageOut]:
    try:
        pages = service.list_pages(project_id, document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return [
        DocumentPageOut(id=p.id, page_number=p.page_number, text=p.text) for p in pages
    ]


@router.get("/documents/{document_id}/chunks", response_model=list[DocumentChunkOut])
def get_chunks(
    document_id: UUID,
    project_id: UUID = Query(...),
    service: DocumentService = Depends(get_document_service),
) -> list[DocumentChunkOut]:
    try:
        chunks = service.list_chunks(project_id, document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return [
        DocumentChunkOut(
            id=c.id,
            page_number=c.page_number,
            chunk_index=c.chunk_index,
            text=c.text,
            char_start=c.char_start,
            char_end=c.char_end,
        )
        for c in chunks
    ]


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: UUID,
    project_id: UUID = Query(...),
    service: DocumentService = Depends(get_document_service),
    store: LocalDocumentStore = Depends(get_document_store),
) -> None:
    """Destructive: clients must require explicit confirmation first."""
    storage_key = service.delete_document(project_id, document_id)
    if storage_key is None:
        raise HTTPException(status_code=404, detail="Document not found")
    store.delete(storage_key)


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_job(
    job_id: UUID,
    project_id: UUID = Query(...),
    service: DocumentService = Depends(get_document_service),
) -> JobOut:
    job = service.get_job(project_id, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobOut(
        id=job.id,
        project_id=job.project_id,
        job_type=job.job_type.value,
        status=job.status,
        result_json=job.result_json,
        error_code=job.error_code,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.post(
    "/evidence", response_model=EvidenceOut, status_code=status.HTTP_201_CREATED
)
def issue_evidence(
    payload: EvidenceIssueIn,
    project_id: UUID = Query(...),
    service: EvidenceService = Depends(get_evidence_service),
) -> EvidenceOut:
    try:
        evidence = service.issue(
            project_id,
            payload.document_id,
            payload.chunk_id,
            payload.quote,
            payload.source_hash,
        )
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return EvidenceOut(
        id=evidence.id,
        project_id=evidence.project_id,
        document_id=evidence.document_id,
        chunk_id=evidence.chunk_id,
        page_number=evidence.page_number,
        quote=evidence.quote,
        source_hash=evidence.source_hash,
        status=evidence.status,
    )
