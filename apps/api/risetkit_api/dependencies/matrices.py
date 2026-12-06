"""Matrix service composition, reusing the shared provider dependency."""

from __future__ import annotations

from fastapi import Depends
from risetkit_agent import MatrixExtractor
from risetkit_core.application import MatrixService
from risetkit_core.config import get_settings
from sqlalchemy.orm import Session

from risetkit_api.db import get_session
from risetkit_api.dependencies.qa import get_provider
from risetkit_api.repositories import (
    SqlDocumentRepository,
    SqlEvidenceRepository,
    SqlMatrixRepository,
)


def get_matrix_service(session: Session = Depends(get_session)) -> MatrixService | None:
    provider = get_provider()
    if provider is None:
        return None
    return MatrixService(
        matrices=SqlMatrixRepository(session),
        documents=SqlDocumentRepository(session),
        evidence=SqlEvidenceRepository(session),
        generator=MatrixExtractor(provider),
        model=get_settings().llm_model or "gpt-4o-mini",
    )
