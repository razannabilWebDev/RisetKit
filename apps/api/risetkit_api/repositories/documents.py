"""SQLAlchemy implementation of ``DocumentRepository``."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.document import (
    Document,
    DocumentChunk,
    DocumentPage,
)
from risetkit_core.ports.repositories import DocumentRepository
from sqlalchemy import select
from sqlalchemy.orm import Session

from risetkit_api.db.models import (
    DocumentChunkRow,
    DocumentPageRow,
    DocumentRow,
)


def _to_domain(row: DocumentRow) -> Document:
    return Document(
        id=row.id,
        project_id=row.project_id,
        paper_id=row.paper_id,
        original_filename=row.original_filename,
        storage_key=row.storage_key,
        sha256=row.sha256,
        mime_type=row.mime_type,
        size_bytes=row.size_bytes,
        status=row.status,
        page_count=row.page_count,
        error_code=row.error_code,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class SqlDocumentRepository(DocumentRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, document: Document) -> Document:
        self._session.add(
            DocumentRow(
                id=document.id,
                project_id=document.project_id,
                paper_id=document.paper_id,
                original_filename=document.original_filename,
                storage_key=document.storage_key,
                sha256=document.sha256,
                mime_type=document.mime_type,
                size_bytes=document.size_bytes,
                status=document.status,
                page_count=document.page_count,
                error_code=document.error_code,
                created_at=document.created_at,
                updated_at=document.updated_at,
            )
        )
        self._session.commit()
        return document

    def save(self, document: Document) -> Document:
        row = self._session.get(DocumentRow, document.id)
        if row is None:
            raise LookupError(f"Document not found: {document.id}")
        row.status = document.status
        row.page_count = document.page_count
        row.error_code = document.error_code
        row.updated_at = datetime.now(UTC)
        self._session.commit()
        return document

    def get(self, document_id: UUID) -> Document | None:
        row = self._session.get(DocumentRow, document_id)
        return _to_domain(row) if row is not None else None

    def get_for_project(self, project_id: UUID, document_id: UUID) -> Document | None:
        document = self.get(document_id)
        return (
            document
            if document is not None and document.project_id == project_id
            else None
        )

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Document]:
        rows = self._session.scalars(
            select(DocumentRow)
            .where(DocumentRow.project_id == project_id)
            .order_by(DocumentRow.created_at.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [_to_domain(row) for row in rows]

    def save_pages_and_chunks(
        self,
        document_id: UUID,
        pages: Sequence[DocumentPage],
        chunks: Sequence[DocumentChunk],
    ) -> None:
        self._session.add_all(
            [
                DocumentPageRow(
                    id=page.id,
                    document_id=document_id,
                    page_number=page.page_number,
                    extracted_text=page.text,
                )
                for page in pages
            ]
        )
        self._session.add_all(
            [
                DocumentChunkRow(
                    id=chunk.id,
                    document_id=document_id,
                    page_number=chunk.page_number,
                    chunk_index=chunk.chunk_index,
                    text=chunk.text,
                    char_start=chunk.char_start,
                    char_end=chunk.char_end,
                )
                for chunk in chunks
            ]
        )
        self._session.commit()

    def list_pages(self, document_id: UUID) -> Sequence[DocumentPage]:
        rows = self._session.scalars(
            select(DocumentPageRow)
            .where(DocumentPageRow.document_id == document_id)
            .order_by(DocumentPageRow.page_number)
        ).all()
        return [
            DocumentPage(
                id=row.id,
                page_number=row.page_number,
                text=row.extracted_text,
            )
            for row in rows
        ]

    def list_chunks(self, document_id: UUID) -> Sequence[DocumentChunk]:
        rows = self._session.scalars(
            select(DocumentChunkRow)
            .where(DocumentChunkRow.document_id == document_id)
            .order_by(DocumentChunkRow.page_number, DocumentChunkRow.chunk_index)
        ).all()
        return [
            DocumentChunk(
                id=row.id,
                page_number=row.page_number,
                chunk_index=row.chunk_index,
                text=row.text,
                char_start=row.char_start,
                char_end=row.char_end,
            )
            for row in rows
        ]

    def get_chunk(self, document_id: UUID, chunk_id: UUID) -> DocumentChunk | None:
        row = self._session.get(DocumentChunkRow, chunk_id)
        if row is None or row.document_id != document_id:
            return None
        return DocumentChunk(
            id=row.id,
            page_number=row.page_number,
            chunk_index=row.chunk_index,
            text=row.text,
            char_start=row.char_start,
            char_end=row.char_end,
        )

    def delete(self, document_id: UUID) -> Document | None:
        document = self.get(document_id)
        row = self._session.get(DocumentRow, document_id)
        if row is None:
            return None
        self._session.delete(row)
        self._session.commit()
        return document
