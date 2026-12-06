"""Evidence-grounded answer domain objects.

Every claim must reference server-issued evidence IDs. The model's output is
untrusted until the application service validates it. Missing evidence produces
an explicit abstention — never an invented answer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from risetkit_core.domain.document import EvidenceStatus


@dataclass(slots=True)
class AnswerClaim:
    """One answer claim linked to validated evidence."""

    text: str
    status: EvidenceStatus
    evidence_ids: list[UUID] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("Claim text must not be empty")


@dataclass(slots=True)
class ResearchAnswer:
    """Structured result of a document-grounded question."""

    project_id: UUID
    answer: str
    claims: list[AnswerClaim] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    abstained: bool = False
    provider: str = ""
    model: str = ""
    id: UUID = field(default_factory=uuid4)

    @property
    def evidence_ids(self) -> list[UUID]:
        return [
            evidence_id for claim in self.claims for evidence_id in claim.evidence_ids
        ]

    def __post_init__(self) -> None:
        if not self.abstained and not self.answer.strip():
            raise ValueError("A non-abstained answer must contain text")
