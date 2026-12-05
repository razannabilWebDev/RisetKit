"""SQLAlchemy implementation of ``ProjectRepository``."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.project import ResearchProject
from risetkit_core.ports.repositories import ProjectRepository
from sqlalchemy import select
from sqlalchemy.orm import Session

from risetkit_api.db.models import ProjectRow


class SqlProjectRepository(ProjectRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, project: ResearchProject) -> ResearchProject:
        now = datetime.now(UTC)
        row = ProjectRow(
            id=project.id,
            name=project.name,
            description=project.description,
            research_question=project.research_question,
            locale=project.locale,
            created_at=now,
            updated_at=now,
        )
        self._session.add(row)
        self._session.commit()
        return project

    def get(self, project_id: UUID) -> ResearchProject | None:
        row = self._session.get(ProjectRow, project_id)
        if row is None:
            return None
        return ResearchProject(
            id=row.id,
            name=row.name,
            description=row.description,
            research_question=row.research_question,
            locale=row.locale,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    def list(self, limit: int, offset: int) -> Sequence[ResearchProject]:
        rows = self._session.scalars(
            select(ProjectRow)
            .order_by(ProjectRow.created_at.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [
            ResearchProject(
                id=row.id,
                name=row.name,
                description=row.description,
                research_question=row.research_question,
                locale=row.locale,
                created_at=row.created_at,
                updated_at=row.updated_at,
            )
            for row in rows
        ]

    def update(self, project: ResearchProject) -> ResearchProject:
        row = self._session.get(ProjectRow, project.id)
        if row is None:
            raise LookupError(f"Project not found: {project.id}")
        row.name = project.name
        row.description = project.description
        row.research_question = project.research_question
        row.locale = project.locale
        row.updated_at = datetime.now(UTC)
        self._session.commit()
        return project

    def delete(self, project_id: UUID) -> bool:
        row = self._session.get(ProjectRow, project_id)
        if row is None:
            return False
        self._session.delete(row)
        self._session.commit()
        return True
