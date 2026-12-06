"""Regression: ORM enum values must match the migration's lowercase values.

Postgres rejects 'QUEUED' where the migration declared 'queued'. SQLite does
not, so this must be asserted explicitly rather than relying on local tests.
"""

from __future__ import annotations

from risetkit_api.db.models import DocumentRow, EvidenceRow, ResearchJobRow
from risetkit_core.domain.document import DocumentStatus, EvidenceStatus, JobStatus


def _stored_values(column: object) -> list[str]:
    return [str(value) for value in column.type.enums]  # type: ignore[attr-defined]


def test_document_status_enum_values_are_lowercase() -> None:
    assert _stored_values(DocumentRow.status) == [s.value for s in DocumentStatus]


def test_job_status_enum_values_are_lowercase() -> None:
    assert _stored_values(ResearchJobRow.status) == [s.value for s in JobStatus]


def test_evidence_status_enum_values_are_lowercase() -> None:
    assert _stored_values(EvidenceRow.status) == [s.value for s in EvidenceStatus]
