"""Project paper routes: save, list, remove (project-scoped)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from risetkit_core.application import PaperService
from risetkit_core.application.papers import ProjectNotFoundError
from risetkit_core.domain.paper import DOI, Paper, PaperMetadata

from risetkit_api.dependencies import get_paper_service
from risetkit_api.schemas.papers import PaperOut, PaperSaveIn, PaperSaveOut

router = APIRouter(prefix="/projects/{project_id}/papers", tags=["papers"])


def _out(paper: Paper) -> PaperOut:
    """Map the domain Paper to its transport DTO.

    ``Paper.doi`` is a value object; the API contract exposes its normalised
    string form instead.
    """
    return PaperOut(
        id=paper.id,
        title=paper.title,
        source=paper.source,
        source_id=paper.source_id,
        doi=str(paper.doi) if paper.doi else None,
        authors=list(paper.authors),
        year=paper.year,
        venue=paper.venue,
        abstract=paper.abstract,
        source_url=paper.source_url,
        retrieved_at=paper.retrieved_at,
        metadata_completeness=paper.metadata_completeness,
    )


@router.post("", response_model=PaperSaveOut, status_code=status.HTTP_201_CREATED)
def save_paper(
    project_id: UUID,
    payload: PaperSaveIn,
    service: PaperService = Depends(get_paper_service),
) -> PaperSaveOut:
    doi: DOI | None = None
    if payload.doi:
        try:
            doi = DOI(payload.doi)
        except ValueError:
            doi = None
    metadata = PaperMetadata(
        title=payload.title,
        source=payload.source,
        source_id=payload.source_id,
        doi=doi,
        authors=tuple(payload.authors),
        year=payload.year,
        venue=payload.venue,
        abstract=payload.abstract,
        source_url=payload.source_url,
        retrieved_at=payload.retrieved_at or datetime.now(UTC),
    )
    try:
        paper, created = service.save(project_id, metadata, payload.notes)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return PaperSaveOut(paper=_out(paper), created=created, duplicate=not created)


@router.get("", response_model=list[PaperOut])
def list_project_papers(
    project_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: PaperService = Depends(get_paper_service),
) -> list[PaperOut]:
    try:
        papers = service.list_for_project(project_id, limit=limit, offset=offset)
    except ProjectNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return [_out(paper) for paper in papers]


@router.delete("/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_paper(
    project_id: UUID,
    paper_id: UUID,
    service: PaperService = Depends(get_paper_service),
) -> None:
    """Destructive: clients must require explicit confirmation."""
    if not service.remove(project_id, paper_id):
        raise HTTPException(status_code=404, detail="Project paper not found")
