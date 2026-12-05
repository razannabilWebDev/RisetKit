"""Repository ports implemented by SQLAlchemy infrastructure.

Core and application services depend on these abstractions, never on ORM
classes. Project scoping is enforced at this boundary.
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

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
