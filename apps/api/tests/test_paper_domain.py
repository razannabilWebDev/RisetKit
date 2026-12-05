"""Unit tests for DOI normalisation and duplicate rules."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from risetkit_core.domain.paper import DOI, Paper, PaperMetadata, is_probable_duplicate


def _metadata(title: str, doi: str | None = None) -> PaperMetadata:
    return PaperMetadata(
        title=title,
        source="openalex",
        source_id="W1",
        doi=DOI(doi) if doi else None,
        retrieved_at=datetime.now(UTC),
    )


def _existing(title: str, doi: str | None = None) -> Paper:
    return Paper(
        title=title,
        source="openalex",
        source_id="W2",
        doi=DOI(doi) if doi else None,
        retrieved_at=datetime.now(UTC),
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("https://doi.org/10.1000/ABC", "10.1000/abc"),
        ("doi:10.1000/abc", "10.1000/abc"),
        ("  10.1000/AbC  ", "10.1000/abc"),
        ("10.1000/abc.", "10.1000/abc"),
    ],
)
def test_doi_normalisation(raw: str, expected: str) -> None:
    assert str(DOI(raw)) == expected


def test_doi_requires_slash() -> None:
    with pytest.raises(ValueError, match="Invalid DOI"):
        DOI("not-a-doi")


def test_doi_url_is_canonical() -> None:
    assert DOI("https://doi.org/10.1000/abc").url == "https://doi.org/10.1000/abc"


def test_duplicate_by_normalised_doi() -> None:
    assert is_probable_duplicate(
        _metadata("Different title", "https://doi.org/10.1000/abc"),
        _existing("Original title", "10.1000/ABC"),
    )


def test_duplicate_by_conservative_title() -> None:
    assert is_probable_duplicate(
        _metadata("  A Study, of Things!  "),
        _existing("a study of things"),
    )


def test_missing_doi_does_not_match_when_titles_differ() -> None:
    assert not is_probable_duplicate(_metadata("Alpha"), _existing("Beta"))


def test_missing_title_never_duplicates() -> None:
    candidate = PaperMetadata(title="Valid", source="openalex", source_id="W1")
    existing = _existing("Valid")
    existing.title = ""
    assert not is_probable_duplicate(candidate, existing)


def test_metadata_completeness_reports_missing_fields() -> None:
    assert _metadata("Only title").metadata_completeness == 0.0
    full = PaperMetadata(
        title="Full",
        source="openalex",
        source_id="W1",
        doi=DOI("10.1000/abc"),
        authors=("A",),
        year=2024,
        venue="Journal",
        abstract="Text",
        retrieved_at=datetime.now(UTC),
    )
    assert full.metadata_completeness == 1.0


def test_paper_metadata_rejects_empty_title() -> None:
    with pytest.raises(ValueError, match="title"):
        PaperMetadata(title="  ", source="x", source_id="1")
