"""Document services, local store and injected PDF extractor."""

from __future__ import annotations

from fastapi import Depends
from risetkit_core.application import DocumentService, EvidenceService
from risetkit_core.application.documents import TextExtractor
from risetkit_core.config import get_settings
from risetkit_core.domain.document import DocumentPage
from risetkit_documents.extraction import extract_pages
from risetkit_documents.storage import LocalDocumentStore
from sqlalchemy.orm import Session

from risetkit_api.db import get_session
from risetkit_api.repositories import (
    SqlDocumentRepository,
    SqlEvidenceRepository,
    SqlJobRepository,
    SqlProjectRepository,
)


class PyMuPDFExtractor:
    """Production extractor backed by ``risetkit_documents``."""

    def extract(self, data: bytes) -> list[DocumentPage]:
        return extract_pages(data)


def get_document_store() -> LocalDocumentStore:
    return LocalDocumentStore(get_settings().data_dir)


def get_extractor() -> TextExtractor:
    return PyMuPDFExtractor()


def get_document_service(
    session: Session = Depends(get_session),
) -> DocumentService:
    return DocumentService(
        SqlDocumentRepository(session),
        SqlJobRepository(session),
        SqlProjectRepository(session),
    )


def get_evidence_service(
    session: Session = Depends(get_session),
) -> EvidenceService:
    return EvidenceService(
        SqlDocumentRepository(session), SqlEvidenceRepository(session)
    )
