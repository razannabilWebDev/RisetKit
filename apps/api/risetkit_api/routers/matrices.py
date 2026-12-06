"""Literature matrix routes (project-scoped, editable, exportable)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from risetkit_core.application import MatrixService
from risetkit_core.domain.matrix import REQUIRED_FIELDS, LiteratureMatrix

from risetkit_api.dependencies import get_matrix_service
from risetkit_api.schemas.matrices import (
    CellUpdateIn,
    MatrixCellOut,
    MatrixGenerateIn,
    MatrixOut,
    MatrixRowOut,
)

router = APIRouter(tags=["matrix"])


def _out(matrix: LiteratureMatrix) -> MatrixOut:
    return MatrixOut(
        id=matrix.id,
        project_id=matrix.project_id,
        title=matrix.title,
        rows=[
            MatrixRowOut(
                source_label=row.source_label,
                source_id=row.source_id,
                source_type=row.source_type,
                cells={
                    name: MatrixCellOut(
                        field=cell.field,
                        value=cell.value,
                        evidence_ids=cell.evidence_ids,
                        status=cell.status,
                        edited=cell.edited,
                    )
                    for name, cell in row.cells.items()
                },
            )
            for row in matrix.rows
        ],
        created_at=matrix.created_at,
        updated_at=matrix.updated_at,
    )


def _require(service: MatrixService | None) -> MatrixService:
    if service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "LLM provider is not configured. "
                "Set LLM_API_KEY and LLM_MODEL on the server."
            ),
        )
    return service


@router.post(
    "/projects/{project_id}/matrices",
    response_model=MatrixOut,
    status_code=status.HTTP_201_CREATED,
)
def generate_matrix(
    project_id: UUID,
    payload: MatrixGenerateIn,
    service: MatrixService | None = Depends(get_matrix_service),
) -> MatrixOut:
    try:
        matrix = _require(service).generate(
            project_id, payload.title, payload.source_ids
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _out(matrix)


@router.get("/matrices/{matrix_id}", response_model=MatrixOut)
def get_matrix(
    matrix_id: UUID,
    project_id: UUID = Query(...),
    service: MatrixService | None = Depends(get_matrix_service),
) -> MatrixOut:
    matrix = _require(service).get(project_id, matrix_id)
    if matrix is None:
        raise HTTPException(status_code=404, detail="Matrix not found")
    return _out(matrix)


@router.patch("/matrices/{matrix_id}/cells", response_model=MatrixOut)
def update_cell(
    matrix_id: UUID,
    payload: CellUpdateIn,
    project_id: UUID = Query(...),
    service: MatrixService | None = Depends(get_matrix_service),
) -> MatrixOut:
    if payload.field not in REQUIRED_FIELDS:
        raise HTTPException(status_code=422, detail="Unknown matrix field")
    matrix = _require(service).update_cell(
        project_id,
        matrix_id,
        payload.source_id,
        payload.field,
        payload.value,
        payload.evidence_ids,
    )
    if matrix is None:
        raise HTTPException(status_code=404, detail="Matrix not found")
    return _out(matrix)


@router.get("/matrices/{matrix_id}/export")
def export_matrix(
    matrix_id: UUID,
    project_id: UUID = Query(...),
    fmt: str = Query(default="md", pattern="^(csv|md)$"),
    service: MatrixService | None = Depends(get_matrix_service),
) -> Response:
    resolved = _require(service)
    matrix = resolved.get(project_id, matrix_id)
    if matrix is None:
        raise HTTPException(status_code=404, detail="Matrix not found")
    content = resolved.export(matrix, fmt)
    media_type = "text/csv" if fmt == "csv" else "text/markdown"
    filename = f"matrix-{matrix_id}.{fmt if fmt == 'csv' else 'md'}"
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
