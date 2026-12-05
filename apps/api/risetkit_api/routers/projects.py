"""Project CRUD routes (thin HTTP layer)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from risetkit_core.application import ProjectService

from risetkit_api.dependencies import get_project_service
from risetkit_api.schemas.projects import (
    ProjectCreateIn,
    ProjectOut,
    ProjectUpdateIn,
)

router = APIRouter(prefix="/projects", tags=["projects"])


def _out(project: object) -> ProjectOut:
    return ProjectOut.model_validate(project, from_attributes=True)


@router.get("", response_model=list[ProjectOut])
def list_projects(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: ProjectService = Depends(get_project_service),
) -> list[ProjectOut]:
    return [_out(p) for p in service.list(limit=limit, offset=offset)]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateIn,
    service: ProjectService = Depends(get_project_service),
) -> ProjectOut:
    try:
        project = service.create(
            name=payload.name,
            description=payload.description,
            research_question=payload.research_question,
            locale=payload.locale,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _out(project)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> ProjectOut:
    project = service.get(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return _out(project)


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: UUID,
    payload: ProjectUpdateIn,
    service: ProjectService = Depends(get_project_service),
) -> ProjectOut:
    try:
        project = service.update(
            project_id,
            name=payload.name,
            description=payload.description,
            research_question=payload.research_question,
            locale=payload.locale,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return _out(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> None:
    """Destructive: clients must require explicit confirmation before calling."""
    if not service.delete(project_id):
        raise HTTPException(status_code=404, detail="Project not found")
