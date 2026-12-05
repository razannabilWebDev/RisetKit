"""Project use cases."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from risetkit_core.domain.project import ResearchProject
from risetkit_core.ports.repositories import ProjectRepository


class ProjectService:
    """Coordinate project CRUD through the repository port."""

    def __init__(self, repository: ProjectRepository) -> None:
        self._repository = repository

    def create(
        self,
        name: str,
        description: str = "",
        research_question: str = "",
        locale: str = "en",
    ) -> ResearchProject:
        project = ResearchProject(
            name=name,
            description=description,
            research_question=research_question,
            locale=locale,
        )
        return self._repository.add(project)

    def get(self, project_id: UUID) -> ResearchProject | None:
        return self._repository.get(project_id)

    def list(self, limit: int = 20, offset: int = 0) -> Sequence[ResearchProject]:
        return self._repository.list(limit=limit, offset=offset)

    def update(
        self,
        project_id: UUID,
        *,
        name: str | None = None,
        description: str | None = None,
        research_question: str | None = None,
        locale: str | None = None,
    ) -> ResearchProject | None:
        project = self._repository.get(project_id)
        if project is None:
            return None
        if name is not None:
            project.rename(name)
        if description is not None:
            project.description = description
        if research_question is not None:
            project.research_question = research_question
        if locale is not None:
            if locale not in {"en", "id"}:
                raise ValueError(f"Unsupported locale: {locale!r}")
            project.locale = locale
        project.touch()
        return self._repository.update(project)

    def delete(self, project_id: UUID) -> bool:
        """Destructive: callers must require explicit confirmation."""
        return self._repository.delete(project_id)
