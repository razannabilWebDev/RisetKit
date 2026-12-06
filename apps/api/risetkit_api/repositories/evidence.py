"""SQLAlchemy implementation of ``EvidenceRepository``."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.document import Evidence
from risetkit_core.ports.repositories import EvidenceRepository
from sqlalchemy import select
from sqlalchemy.orm import Session

from risetkit_api.db.models import EvidenceRow


def _to_domain(row: EvidenceRow) -> Evidence:
    return Evidence(
        id=row.id,
        project_id=row.project_id,
        document_id=row.document_id,
        chunk_id=row.chunk_id,
        page_number=row.page_number,
        quote=row.quote,
        source_hash=row.source_hash,
        status=row.status,
    )


class SqlEvidenceRepository(EvidenceRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, evidence: Evidence) -> Evidence:
        self._session.add(
            EvidenceRow(
                id=evidence.id,
                project_id=evidence.project_id,
                document_id=evidence.document_id,
                chunk_id=evidence.chunk_id,
                page_number=evidence.page_number,
                quote=evidence.quote,
                source_hash=evidence.source_hash,
                status=evidence.status,
                created_at=datetime.now(UTC),
            )
        )
        self._session.commit()
        return evidence

    def get_for_project(self, project_id: UUID, evidence_id: UUID) -> Evidence | None:
        row = self._session.get(EvidenceRow, evidence_id)
        if row is None or row.project_id != project_id:
            return None
        return _to_domain(row)

    def list_for_project(self, project_id: UUID) -> Sequence[Evidence]:
        rows = self._session.scalars(
            select(EvidenceRow)
            .where(EvidenceRow.project_id == project_id)
            .order_by(EvidenceRow.created_at)
        ).all()
        return [_to_domain(row) for row in rows]
