"""Question/answer transport schemas."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field
from risetkit_core.domain.document import EvidenceStatus


class QuestionIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ClaimOut(BaseModel):
    text: str
    status: EvidenceStatus
    evidence_ids: list[UUID]


class AnswerOut(BaseModel):
    id: UUID
    project_id: UUID
    answer: str
    claims: list[ClaimOut]
    limitations: list[str]
    abstained: bool
    provider: str
    model: str


class ProviderOut(BaseModel):
    """Non-secret provider metadata. Never includes an API key."""

    configured: bool
    provider: str
    model: str
    base_url: str | None = None
    timeout_seconds: int


class ProviderIn(BaseModel):
    """Provider selection only. The key is supplied via server environment."""

    provider: str = Field(default="openai-compatible")
    model: str = Field(min_length=1)
    base_url: str | None = None
    timeout_seconds: int = Field(default=30, ge=1, le=300)
    max_output_tokens: int | None = Field(default=None, ge=1)
