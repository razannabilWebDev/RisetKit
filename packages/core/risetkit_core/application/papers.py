"""Paper saving / duplicate-detection use cases."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from risetkit_core.domain.paper import Paper, PaperMetadata, is_probable_duplicate
from risetkit_core.ports.repositories import PaperRepository, ProjectRepository


class PaperService:
    """Save external metadata into a project with conservative deduplication."""

    def __init__(self, papers: PaperRepository, projects: ProjectRepository) -> None:
        self._papers = papers
        self._projects = projects

    def save(
        self, project_id: UUID, metadata: PaperMetadata, notes: str = ""
    ) -> tuple[Paper, bool]:
        """Return ``(paper, created)``.

        If a probable duplicate exists, the existing paper is returned with
        ``created=False`` rather than creating a second record. Missing DOI /
        title stays missing and never fabricates a match.
        """
        if self._projects.get(project_id) is None:
            raise ProjectNotFoundError(project_id)

        duplicate = self._papers.find_duplicate(project_id, metadata)
        if duplicate is not None:
            return duplicate, False

        paper = Paper(
            title=metadata.title,
            source=metadata.source,
            source_id=metadata.source_id,
            doi=metadata.doi,
            authors=metadata.authors,
            year=metadata.year,
            venue=metadata.venue,
            abstract=metadata.abstract,
            source_url=metadata.source_url,
            retrieved_at=metadata.retrieved_at,
        )
        return self._papers.add(paper, project_id, notes), True

    def list_for_project(
        self, project_id: UUID, limit: int = 20, offset: int = 0
    ) -> Sequence[Paper]:
        if self._projects.get(project_id) is None:
            raise ProjectNotFoundError(project_id)
        return self._papers.list_for_project(project_id, limit, offset)

    def remove(self, project_id: UUID, paper_id: UUID) -> bool:
        return self._papers.delete_from_project(project_id, paper_id)


class ProjectNotFoundError(LookupError):
    """Raised when a paper operation targets a non-existent project."""

    def __init__(self, project_id: UUID) -> None:
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


__all__ = ["PaperService", "ProjectNotFoundError", "is_probable_duplicate"]
