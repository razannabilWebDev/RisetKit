"""Domain entities, value objects and rules (framework-independent)."""

from risetkit_core.domain.answer import AnswerClaim, ResearchAnswer
from risetkit_core.domain.document import (
    Document,
    DocumentChunk,
    DocumentPage,
    DocumentStatus,
    Evidence,
    EvidenceStatus,
    JobStatus,
    JobType,
    ResearchJob,
)
from risetkit_core.domain.matrix import (
    NOT_FOUND,
    REQUIRED_FIELDS,
    LiteratureMatrix,
    MatrixCell,
    MatrixRow,
)
from risetkit_core.domain.paper import DOI, Paper, PaperMetadata
from risetkit_core.domain.project import ResearchProject

__all__ = [
    "AnswerClaim",
    "DOI",
    "Document",
    "DocumentChunk",
    "DocumentPage",
    "DocumentStatus",
    "Evidence",
    "EvidenceStatus",
    "JobStatus",
    "JobType",
    "LiteratureMatrix",
    "MatrixCell",
    "MatrixRow",
    "NOT_FOUND",
    "REQUIRED_FIELDS",
    "Paper",
    "PaperMetadata",
    "ResearchAnswer",
    "ResearchJob",
    "ResearchProject",
]
