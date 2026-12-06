"""Structured matrix output schema."""

from __future__ import annotations

from pydantic import BaseModel, Field
from risetkit_core.domain.matrix import NOT_FOUND, REQUIRED_FIELDS


class MatrixRowSchema(BaseModel):
    source_id: str
    objective: str = NOT_FOUND
    method: str = NOT_FOUND
    sample: str = NOT_FOUND
    data: str = NOT_FOUND
    findings: str = NOT_FOUND
    limitations: str = NOT_FOUND
    evidence_ids: dict[str, list[str]] = Field(default_factory=dict)


class MatrixSchema(BaseModel):
    rows: list[MatrixRowSchema] = Field(default_factory=list)

    @property
    def field_names(self) -> tuple[str, ...]:
        return REQUIRED_FIELDS
