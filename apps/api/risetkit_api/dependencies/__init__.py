"""FastAPI dependency providers."""

from risetkit_core.config import Settings, get_settings

from risetkit_api.dependencies.documents import (
    PyMuPDFExtractor,
    get_document_service,
    get_document_store,
    get_evidence_service,
    get_extractor,
)
from risetkit_api.dependencies.matrices import get_matrix_service
from risetkit_api.dependencies.qa import get_provider, get_qa_service
from risetkit_api.dependencies.services import (
    get_paper_service,
    get_project_service,
)
from risetkit_api.dependencies.sources import get_sources

__all__ = [
    "PyMuPDFExtractor",
    "Settings",
    "get_document_service",
    "get_document_store",
    "get_evidence_service",
    "get_extractor",
    "get_matrix_service",
    "get_paper_service",
    "get_project_service",
    "get_provider",
    "get_qa_service",
    "get_settings",
    "get_sources",
]
