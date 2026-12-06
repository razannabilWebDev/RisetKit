"""Matrix transport schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class MatrixCellOut(BaseModel):
    field: str
    value: str
    evidence_ids: list[UUID]
    status: str
    edited: bool


class MatrixRowOut(BaseModel):
    source_label: str
    source_id: str
    source_type: str
    cells: dict[str, MatrixCellOut]


class MatrixOut(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    rows: list[MatrixRowOut]
    created_at: datetime
    updated_at: datetime


class MatrixGenerateIn(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    source_ids: list[str] = Field(min_length=1)


class CellUpdateIn(BaseModel):
    source_id: str = Field(min_length=1)
    field: str = Field(min_length=1)
    value: str
    evidence_ids: list[UUID] | None = None
