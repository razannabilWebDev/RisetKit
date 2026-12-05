"""OpenAlex adapter.

Metadata-first: an OpenAlex record is bibliographic metadata, not proof that
full text is accessible. Missing fields stay ``None``.
"""

from __future__ import annotations

from typing import Any

import httpx
from risetkit_core.domain.paper import DOI, PaperMetadata

from risetkit_sources.base import SearchPage, SourceAdapter, SourceError

_API_URL = "https://api.openalex.org/works"
_TIMEOUT = 10.0


class OpenAlexAdapter(SourceAdapter):
    name = "openalex"

    def __init__(
        self,
        client: httpx.Client | None = None,
        *,
        api_key: str = "",
        mailto: str = "",
    ) -> None:
        self._client = client or httpx.Client(timeout=_TIMEOUT)
        self._api_key = api_key
        self._mailto = mailto

    def search(self, query: str, *, page: int = 1, per_page: int = 20) -> SearchPage:
        params: dict[str, Any] = {
            "search": query,
            "page": max(page, 1),
            "per-page": min(max(per_page, 1), 200),
        }
        if self._mailto:
            params["mailto"] = self._mailto
        if self._api_key:
            params["api_key"] = self._api_key
        try:
            response = self._client.get(_API_URL, params=params)
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceError(f"OpenAlex search failed: {type(exc).__name__}") from exc
        results = [
            self.normalize(item)
            for item in payload.get("results", [])
            if isinstance(item, dict)
        ]
        return SearchPage(
            results=results,
            total=payload.get("meta", {}).get("count"),
            page=page,
            per_page=per_page,
            source=self.name,
        )

    def get_by_id(self, source_id: str) -> PaperMetadata | None:
        try:
            response = self._client.get(f"{_API_URL}/{source_id}")
            if response.status_code == 404:
                return None
            response.raise_for_status()
            return self.normalize(response.json())
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceError(f"OpenAlex lookup failed: {type(exc).__name__}") from exc

    def normalize(self, raw_record: object) -> PaperMetadata:
        if not isinstance(raw_record, dict):
            raise SourceError("OpenAlex record is not an object")
        record: dict[str, Any] = raw_record
        title = str(record.get("title") or record.get("display_name") or "").strip()
        if not title:
            raise SourceError("OpenAlex record has no title")

        doi: DOI | None = None
        raw_doi = record.get("doi")
        if isinstance(raw_doi, str) and raw_doi.strip():
            try:
                doi = DOI(raw_doi)
            except ValueError:
                doi = None

        authors = tuple(
            str(a.get("author", {}).get("display_name", "")).strip()
            for a in record.get("authorships", [])
            if isinstance(a, dict)
            and isinstance(a.get("author"), dict)
            and str(a["author"].get("display_name", "")).strip()
        )
        year = record.get("publication_year")
        year = year if isinstance(year, int) else None

        primary_location = record.get("primary_location")
        venue: str | None = None
        if isinstance(primary_location, dict):
            source = primary_location.get("source")
            if isinstance(source, dict):
                venue = source.get("display_name") or None

        return PaperMetadata(
            title=title,
            source=self.name,
            source_id=str(record.get("id") or ""),
            doi=doi,
            authors=authors,
            year=year,
            venue=venue,
            abstract=_decode_inverted_index(record.get("abstract_inverted_index")),
            source_url=record.get("id") if isinstance(record.get("id"), str) else None,
        )


def _decode_inverted_index(raw: object) -> str | None:
    """Rebuild an abstract from OpenAlex's inverted index, preserving order.

    Returns ``None`` when the source did not provide an abstract — never a
    placeholder or invented text.
    """
    if not isinstance(raw, dict):
        return None
    positions: list[tuple[int, str]] = []
    for word, indexes in raw.items():
        if not isinstance(word, str) or not isinstance(indexes, list):
            continue
        for position in indexes:
            if isinstance(position, int):
                positions.append((position, word))
    if not positions:
        return None
    positions.sort(key=lambda item: item[0])
    return " ".join(word for _, word in positions)
