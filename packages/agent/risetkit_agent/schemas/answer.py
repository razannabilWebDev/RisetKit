"""Structured output schema the model must produce."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ClaimSchema(BaseModel):
    text: str = Field(min_length=1)
    status: str = Field(default="verified")
    evidence_ids: list[str] = Field(default_factory=list)


class AnswerSchema(BaseModel):
    answer: str
    claims: list[ClaimSchema] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    abstained: bool = False
