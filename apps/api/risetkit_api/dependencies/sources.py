"""Literature source adapters as a dependency (no network call at import)."""

from __future__ import annotations

from collections.abc import Iterator

import httpx
from risetkit_core.config import get_settings
from risetkit_sources.base import SourceAdapter
from risetkit_sources.crossref import CrossrefAdapter
from risetkit_sources.openalex import OpenAlexAdapter


def get_sources() -> Iterator[dict[str, SourceAdapter]]:
    settings = get_settings()
    with httpx.Client(timeout=10.0) as client:
        yield {
            "openalex": OpenAlexAdapter(
                client,
                api_key=getattr(settings, "openalex_api_key", ""),
                mailto=getattr(settings, "crossref_mailto", ""),
            ),
            "crossref": CrossrefAdapter(
                client, mailto=getattr(settings, "crossref_mailto", "")
            ),
        }
