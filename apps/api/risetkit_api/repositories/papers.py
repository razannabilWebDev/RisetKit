"""SQLAlchemy implementation of ``PaperRepository``."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.paper import DOI, Paper, PaperMetadata, is_probable_duplicate
from risetkit_core.ports.repositories import PaperRepository
from sqlalchemy import select
from sqlalchemy.orm import Session

from risetkit_api.db.models import PaperRow, ProjectPaperRow


def _to_domain(row: PaperRow) -> Paper:
    return Paper(
        id=row.id,
        title=row.title,
        source=row.source,
        source_id=row.source_id,
        doi=DOI(row.normalized_doi) if row.normalized_doi else None,
        authors=tuple(row.authors_json or ()),
        year=row.year,
        venue=row.venue,
        abstract=row.abstract,
        retrieved_at=row.retrieved_at,
    )


class SqlPaperRepository(PaperRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, paper: Paper, project_id: UUID, notes: str = "") -> Paper:
        row = PaperRow(
            id=paper.id,
            normalized_doi=str(paper.doi) if paper.doi else None,
            title=paper.title,
            authors_json=list(paper.authors),
            year=paper.year,
            venue=paper.venue,
            abstract=paper.abstract,
            source=paper.source,
            source_id=paper.source_id,
            source_metadata_json={
                "source": paper.source,
                "source_id": paper.source_id,
                "source_url": paper.source_url,
            },
            retrieved_at=paper.retrieved_at or datetime.now(UTC),
        )
        self._session.add(row)
        self._session.add(
            ProjectPaperRow(
                project_id=project_id,
                paper_id=paper.id,
                status="saved",
                notes=notes,
                created_at=datetime.now(UTC),
            )
        )
        self._session.commit()
        return paper

    def get_for_project(self, project_id: UUID, paper_id: UUID) -> Paper | None:
        link = self._session.get(ProjectPaperRow, (project_id, paper_id))
        if link is None:
            return None
        row = self._session.get(PaperRow, paper_id)
        return _to_domain(row) if row is not None else None

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Paper]:
        rows = self._session.scalars(
            select(PaperRow)
            .join(ProjectPaperRow, ProjectPaperRow.paper_id == PaperRow.id)
            .where(ProjectPaperRow.project_id == project_id)
            .order_by(ProjectPaperRow.created_at.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [_to_domain(row) for row in rows]

    def delete_from_project(self, project_id: UUID, paper_id: UUID) -> bool:
        link = self._session.get(ProjectPaperRow, (project_id, paper_id))
        if link is None:
            return False
        self._session.delete(link)
        paper = self._session.get(PaperRow, paper_id)
        if paper is not None:
            # Keep the paper record if another project still references it.
            still_used = self._session.scalar(
                select(ProjectPaperRow.paper_id)
                .where(ProjectPaperRow.paper_id == paper_id)
                .limit(1)
            )
            if still_used is None:
                self._session.delete(paper)
        self._session.commit()
        return True

    def find_duplicate(self, project_id: UUID, metadata: PaperMetadata) -> Paper | None:
        """Conservative duplicate check scoped to one project."""
        rows = list(
            self._session.scalars(
                select(PaperRow)
                .join(ProjectPaperRow, ProjectPaperRow.paper_id == PaperRow.id)
                .where(ProjectPaperRow.project_id == project_id)
            ).all()
        )
        for row in rows:
            existing = _to_domain(row)
            if is_probable_duplicate(metadata, existing):
                return existing
        return None
