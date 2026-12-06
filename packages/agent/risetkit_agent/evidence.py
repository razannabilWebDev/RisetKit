"""Shared server-side evidence validation for agent workflows."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from risetkit_core.domain.document import EvidenceStatus


def filter_evidence_ids(
    raw_ids: Sequence[str], valid_ids: set[UUID]
) -> tuple[list[UUID], list[str]]:
    """Split model-supplied IDs into trusted and rejected."""
    accepted: list[UUID] = []
    rejected: list[str] = []
    for raw in raw_ids:
        try:
            candidate = UUID(raw)
        except ValueError:
            rejected.append(raw)
            continue
        if candidate in valid_ids:
            accepted.append(candidate)
        else:
            rejected.append(raw)
    return accepted, rejected


def claim_status(evidence_ids: Sequence[UUID]) -> EvidenceStatus:
    """A claim is verified only when at least one server-issued ID resolves."""
    return EvidenceStatus.VERIFIED if evidence_ids else EvidenceStatus.UNVERIFIED
