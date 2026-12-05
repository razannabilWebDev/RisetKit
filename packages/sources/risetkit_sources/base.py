"""Stable source-adapter interface (ARCHITECTURE §4.6)."""

from __future__ import annotations

from dataclasses import dataclass

from risetkit_core.domain.paper import PaperMetadata


class SourceError(RuntimeError):
    """Normalised external-source failure (safe to surface to callers)."""


@dataclass(slots=True)
class SearchPage:
    """A paginated, source-attributed result page."""

    results: list[PaperMetadata]
    total: int | None
    page: int
    per_page: int
    source: str


class SourceAdapter:
    """Contract every literature source implements."""

    name: str = "base"

    def search(self, query: str, *, page: int = 1, per_page: int = 20) -> SearchPage:
        raise NotImplementedError

    def get_by_id(self, source_id: str) -> PaperMetadata | None:
        raise NotImplementedError

    def normalize(self, raw_record: object) -> PaperMetadata:
        raise NotImplementedError
