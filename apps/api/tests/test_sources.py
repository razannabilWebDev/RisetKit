"""Contract tests for source adapters using mocked HTTP (no live calls)."""

from __future__ import annotations

import httpx
import pytest
from risetkit_sources.base import SourceError
from risetkit_sources.crossref import CrossrefAdapter
from risetkit_sources.openalex import OpenAlexAdapter


def _client(handler: object) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))  # type: ignore[arg-type]


def test_openalex_search_normalises_provenance_and_abstract() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("search") == "machine learning"
        return httpx.Response(
            200,
            json={
                "meta": {"count": 1},
                "results": [
                    {
                        "id": "https://openalex.org/W1",
                        "display_name": "A Paper",
                        "doi": "https://doi.org/10.1000/ABC",
                        "publication_year": 2023,
                        "authorships": [{"author": {"display_name": "A. Researcher"}}],
                        "primary_location": {"source": {"display_name": "Journal X"}},
                        "abstract_inverted_index": {
                            "Study": [0],
                            "finds": [1],
                            "results": [2],
                        },
                    }
                ],
            },
        )

    adapter = OpenAlexAdapter(_client(handler))
    page = adapter.search("machine learning")
    assert page.source == "openalex"
    assert page.total == 1
    paper = page.results[0]
    assert paper.title == "A Paper"
    assert str(paper.doi) == "10.1000/abc"
    assert paper.authors == ("A. Researcher",)
    assert paper.year == 2023
    assert paper.venue == "Journal X"
    assert paper.abstract == "Study finds results"
    assert paper.source_url == "https://openalex.org/W1"


def test_openalex_missing_abstract_stays_none() -> None:
    adapter = OpenAlexAdapter(
        _client(
            lambda request: httpx.Response(
                200,
                json={"meta": {"count": 1}, "results": [{"id": "W2", "title": "X"}]},
            )
        )
    )
    result = adapter.search("x").results[0]
    assert result.abstract is None
    assert result.year is None


def test_crossref_search_normalises_jats_abstract() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("query.bibliographic") == "research"
        return httpx.Response(
            200,
            json={
                "message": {
                    "total-results": 1,
                    "items": [
                        {
                            "DOI": "10.1000/abc",
                            "title": ["Crossref Paper"],
                            "author": [{"given": "Grace", "family": "Hopper"}],
                            "published": {"date-parts": [[2022, 3]]},
                            "container-title": ["Journal Y"],
                            "abstract": "<jats:p>Some <i>abstract</i> text.</jats:p>",
                            "URL": "https://doi.org/10.1000/abc",
                        }
                    ],
                }
            },
        )

    adapter = CrossrefAdapter(_client(handler))
    page = adapter.search("research")
    assert page.source == "crossref"
    paper = page.results[0]
    assert str(paper.doi) == "10.1000/abc"
    assert paper.authors == ("Grace Hopper",)
    assert paper.year == 2022
    assert paper.abstract == "Some abstract text."
    assert paper.metadata_completeness == 1.0


def test_source_http_error_is_normalised() -> None:
    adapter = OpenAlexAdapter(
        _client(lambda request: httpx.Response(503, json={"error": "down"}))
    )
    with pytest.raises(SourceError, match="OpenAlex search failed"):
        adapter.search("x")


def test_source_get_by_id_404_returns_none() -> None:
    adapter = CrossrefAdapter(_client(lambda request: httpx.Response(404, json={})))
    assert adapter.get_by_id("10.1000/missing") is None
