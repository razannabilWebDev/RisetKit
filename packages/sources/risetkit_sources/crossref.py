"""Crossref adapter.

Crossref metadata is bibliographic only. Missing fields remain ``None`` and
are never guessed.
"""

from __future__ import annotations

import re
from typing import Any

import httpx
from risetkit_core.domain.paper import DOI, PaperMetadata

from risetkit_sources.base import SearchPage, SourceAdapter, SourceError

_API_URL = "https://api.crossref.org/works"
_TIMEOUT = 10.0


class CrossrefAdapter(SourceAdapter):
    name = "crossref"

    def __init__(
        self,
        client: httpx.Client | None = None,
        *,
        mailto: str = "",
    ) -> None:
        self._client = client or httpx.Client(timeout=_TIMEOUT)
        self._mailto = mailto

    def search(self, query: str, *, page: int = 1, per_page: int = 20) -> SearchPage:
        params: dict[str, Any] = {
            "query.bibliographic": query,
            "rows": min(max(per_page, 1), 100),
            "offset": (max(page, 1) - 1) * min(max(per_page, 1), 100),
            "select": "DOI,title,author,published,container-title,abstract,URL",
        }
        if self._mailto:
            params["mailto"] = self._mailto
        try:
            response = self._client.get(_API_URL, params=params)
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceError(f"Crossref search failed: {type(exc).__name__}") from exc
        message = payload.get("message", {}) if isinstance(payload, dict) else {}
        items = message.get("items", []) if isinstance(message, dict) else []
        results = [self.normalize(item) for item in items if isinstance(item, dict)]
        total = message.get("total-results") if isinstance(message, dict) else None
        return SearchPage(
            results=results,
            total=total if isinstance(total, int) else None,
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
            payload = response.json()
            message = payload.get("message") if isinstance(payload, dict) else None
            return self.normalize(message) if isinstance(message, dict) else None
        except (httpx.HTTPError, ValueError) as exc:
            raise SourceError(f"Crossref lookup failed: {type(exc).__name__}") from exc

    def normalize(self, raw_record: object) -> PaperMetadata:
        if not isinstance(raw_record, dict):
            raise SourceError("Crossref record is not an object")
        record: dict[str, Any] = raw_record

        titles = record.get("title")
        title = ""
        if isinstance(titles, list) and titles:
            title = str(titles[0]).strip()
        elif isinstance(titles, str):
            title = titles.strip()
        if not title:
            raise SourceError("Crossref record has no title")

        doi: DOI | None = None
        raw_doi = record.get("DOI")
        if isinstance(raw_doi, str) and raw_doi.strip():
            try:
                doi = DOI(raw_doi)
            except ValueError:
                doi = None

        authors = tuple(
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in record.get("author", [])
            if isinstance(a, dict)
            and (str(a.get("given", "")) + str(a.get("family", ""))).strip()
        )

        year: int | None = None
        published = record.get("published")
        parts = published.get("date-parts") if isinstance(published, dict) else None
        if isinstance(parts, list) and parts and isinstance(parts[0], list):
            candidate = parts[0][0] if parts[0] else None
            if isinstance(candidate, int):
                year = candidate

        containers = record.get("container-title")
        venue: str | None = None
        if isinstance(containers, list) and containers:
            venue = str(containers[0]) or None

        abstract = record.get("abstract")
        if isinstance(abstract, str):
            # Crossref often wraps abstracts in JATS XML tags. Strip only tags,
            # never alter the underlying words.
            abstract = re.sub(r"<[^>]+>", " ", abstract)
            abstract = " ".join(abstract.split()) or None
        else:
            abstract = None

        return PaperMetadata(
            title=title,
            source=self.name,
            source_id=str(record.get("DOI") or ""),
            doi=doi,
            authors=authors,
            year=year,
            venue=venue,
            abstract=abstract,
            source_url=record.get("URL")
            if isinstance(record.get("URL"), str)
            else None,
        )
