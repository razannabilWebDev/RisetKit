"""Project API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator
from risetkit_core.domain.project import SUPPORTED_LOCALES


class ProjectCreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""
    research_question: str = ""
    locale: str = "en"

    @field_validator("locale")
    @classmethod
    def _locale(cls, value: str) -> str:
        if value not in SUPPORTED_LOCALES:
            raise ValueError(f"locale must be one of {sorted(SUPPORTED_LOCALES)}")
        return value


class ProjectUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    research_question: str | None = None
    locale: str | None = None

    @field_validator("locale")
    @classmethod
    def _locale(cls, value: str | None) -> str | None:
        if value is not None and value not in SUPPORTED_LOCALES:
            raise ValueError(f"locale must be one of {sorted(SUPPORTED_LOCALES)}")
        return value


class ProjectOut(BaseModel):
    id: UUID
    name: str
    description: str
    research_question: str
    locale: str
    created_at: datetime
    updated_at: datetime
