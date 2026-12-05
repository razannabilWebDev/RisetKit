"""ResearchProject domain entity.

Pure Python: no FastAPI, no SQLAlchemy. Rules defined here will be reused by
the API application services and (via the REST contract) by the future CLI.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

SUPPORTED_LOCALES = frozenset({"en", "id"})


@dataclass(slots=True)
class ResearchProject:
    """A research workspace. Identity is a non-guessable UUID."""

    name: str
    description: str = ""
    research_question: str = ""
    locale: str = "en"
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Project name must not be empty")
        if self.locale not in SUPPORTED_LOCALES:
            raise ValueError(f"Unsupported locale: {self.locale!r}")

    def rename(self, new_name: str) -> None:
        """Change the project name while preserving the domain invariants."""
        candidate = new_name.strip()
        if not candidate:
            raise ValueError("Project name must not be empty")
        self.name = candidate
        self.touch()

    def touch(self) -> None:
        """Mark the project as updated."""
        self.updated_at = datetime.now(UTC)
