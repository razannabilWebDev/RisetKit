"""Literature discovery routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from risetkit_core.domain.paper import PaperMetadata
from risetkit_sources.base import SourceAdapter, SourceError

from risetkit_api.dependencies import get_sources
from risetkit_api.schemas.papers import PaperSearchResult, SearchResponse

router = APIRouter(prefix="/literature", tags=["literature"])


@router.get("/search", response_model=SearchResponse)
def search_literature(
    q: str = Query(min_length=1, max_length=500),
    source: str = Query(default="openalex"),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    sources: dict[str, SourceAdapter] = Depends(get_sources),
) -> SearchResponse:
    adapter = sources.get(source)
    if adapter is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown source {source!r}. Available: {sorted(sources)}",
        )
    try:
        result = adapter.search(q, page=page, per_page=per_page)
    except SourceError as exc:
        # Safe error: adapter already normalised it (no credentials/raw body).
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return SearchResponse(
        results=[_to_dto(metadata) for metadata in result.results],
        total=result.total,
        page=result.page,
        per_page=result.per_page,
        source=result.source,
    )


def _to_dto(metadata: PaperMetadata) -> PaperSearchResult:
    return PaperSearchResult(
        title=metadata.title,
        source=metadata.source,
        source_id=metadata.source_id,
        doi=str(metadata.doi) if metadata.doi else None,
        authors=list(metadata.authors),
        year=metadata.year,
        venue=metadata.venue,
        abstract=metadata.abstract,
        source_url=metadata.source_url,
        retrieved_at=metadata.retrieved_at,
        metadata_completeness=metadata.metadata_completeness,
    )
