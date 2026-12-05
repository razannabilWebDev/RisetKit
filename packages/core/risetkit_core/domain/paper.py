"""Paper domain entities and DOI value object.

Pure Python: no HTTP framework, no ORM, no source SDK. Missing metadata stays
missing (``None``) — it is never fabricated.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

_DOI_PREFIXES = ("https://doi.org/", "http://doi.org/", "doi:", "DOI:")


@dataclass(frozen=True, slots=True)
class DOI:
    """Normalised Digital Object Identifier.

    Normalisation is deliberately conservative: lowercase, trim whitespace,
    strip a known resolver prefix. It does not perform network validation.
    """

    value: str

    def __post_init__(self) -> None:
        value = self.value.strip()
        for prefix in _DOI_PREFIXES:
            if value.lower().startswith(prefix.lower()):
                value = value[len(prefix) :]
        value = value.strip().rstrip(".").lower()
        if not value or "/" not in value:
            raise ValueError(f"Invalid DOI: {self.value!r}")
        object.__setattr__(self, "value", value)

    def __str__(self) -> str:
        return self.value

    @property
    def url(self) -> str:
        """Canonical resolver URL (never used as proof of full-text access)."""
        return f"https://doi.org/{self.value}"


@dataclass(slots=True)
class PaperMetadata:
    """Normalised bibliographic record from an external source.

    ``source``/``source_id``/``retrieved_at`` preserve provenance. Fields the
    source did not provide remain ``None``.
    """

    title: str
    source: str
    source_id: str
    doi: DOI | None = None
    authors: tuple[str, ...] = ()
    year: int | None = None
    venue: str | None = None
    abstract: str | None = None
    source_url: str | None = None
    retrieved_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Paper title must not be empty")
        self.title = self.title.strip()

    @property
    def metadata_completeness(self) -> float:
        """Fraction of the core optional fields that are present."""
        fields = (self.doi, self.authors, self.year, self.venue, self.abstract)
        return sum(1 for item in fields if item) / len(fields)


@dataclass(slots=True)
class Paper(PaperMetadata):
    """A persisted paper with a server-issued identity."""

    id: UUID = field(default_factory=uuid4)


def is_probable_duplicate(candidate: PaperMetadata, existing: Paper) -> bool:
    """Conservative duplicate rule per PRD FR-LIT-07.

    DOI match (normalised) wins first. Otherwise compare conservative,
    normalised titles — only when both are present. Missing metadata never
    causes a false duplicate.
    """

    if candidate.doi is not None and existing.doi is not None:
        return candidate.doi == existing.doi
    if not candidate.title or not existing.title:
        return False
    return _normalise_title(candidate.title) == _normalise_title(existing.title)


def _normalise_title(title: str) -> str:
    """Lowercase, collapse whitespace and strip punctuation for comparison."""
    cleaned = "".join(
        ch.lower() if ch.isalnum() or ch.isspace() else " " for ch in title
    )
    return " ".join(cleaned.split())
