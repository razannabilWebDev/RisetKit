"""SQLAlchemy implementation of ``MatrixRepository``."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.matrix import (
    LiteratureMatrix,
    MatrixCell,
    MatrixRow,
)
from risetkit_core.ports.repositories import MatrixRepository
from sqlalchemy.orm import Session

from risetkit_api.db.models import LiteratureMatrixRow


def _to_json(matrix: LiteratureMatrix) -> dict[str, object]:
    return {
        "rows": [
            {
                "source_label": row.source_label,
                "source_id": row.source_id,
                "source_type": row.source_type,
                "cells": {
                    name: {
                        "field": cell.field,
                        "value": cell.value,
                        "evidence_ids": [str(e) for e in cell.evidence_ids],
                        "status": cell.status,
                        "edited": cell.edited,
                    }
                    for name, cell in row.cells.items()
                },
            }
            for row in matrix.rows
        ]
    }


def _from_json(project_id: UUID, row: LiteratureMatrixRow) -> LiteratureMatrix:
    payload = row.content_json
    rows: list[MatrixRow] = []
    raw_rows = payload.get("rows", [])
    if not isinstance(raw_rows, list):
        raw_rows = []
    for raw_row in raw_rows:
        if not isinstance(raw_row, dict):
            continue
        cells: dict[str, MatrixCell] = {}
        for name, raw_cell in raw_row.get("cells", {}).items():
            if not isinstance(raw_cell, dict):
                continue
            cells[str(name)] = MatrixCell(
                field=str(raw_cell.get("field", name)),
                value=str(raw_cell.get("value", "")),
                evidence_ids=[UUID(str(e)) for e in raw_cell.get("evidence_ids", [])],
                status=str(raw_cell.get("status", "verified")),
                edited=bool(raw_cell.get("edited", False)),
            )
        rows.append(
            MatrixRow(
                source_label=str(raw_row.get("source_label", "")),
                source_id=str(raw_row.get("source_id", "")),
                source_type=str(raw_row.get("source_type", "")),
                cells=cells,
            )
        )
    matrix = LiteratureMatrix(
        id=row.id,
        project_id=project_id,
        title=row.title,
        rows=rows,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
    for matrix_row in matrix.rows:
        matrix_row.ensure_required_fields()
    return matrix


class SqlMatrixRepository(MatrixRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        self._session.add(
            LiteratureMatrixRow(
                id=matrix.id,
                project_id=matrix.project_id,
                title=matrix.title,
                content_json=_to_json(matrix),
                created_at=matrix.created_at,
                updated_at=matrix.updated_at,
            )
        )
        self._session.commit()
        return matrix

    def get_for_project(
        self, project_id: UUID, matrix_id: UUID
    ) -> LiteratureMatrix | None:
        row = self._session.get(LiteratureMatrixRow, matrix_id)
        if row is None or row.project_id != project_id:
            return None
        return _from_json(project_id, row)

    def save(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        row = self._session.get(LiteratureMatrixRow, matrix.id)
        if row is None:
            raise LookupError(f"Matrix not found: {matrix.id}")
        row.title = matrix.title
        row.content_json = _to_json(matrix)
        row.updated_at = datetime.now(UTC)
        self._session.commit()
        return matrix
