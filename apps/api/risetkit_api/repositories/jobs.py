"""SQLAlchemy implementation of ``JobRepository``."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from risetkit_core.domain.document import JobType, ResearchJob
from risetkit_core.ports.repositories import JobRepository
from sqlalchemy.orm import Session

from risetkit_api.db.models import ResearchJobRow


def _to_domain(row: ResearchJobRow) -> ResearchJob:
    return ResearchJob(
        id=row.id,
        project_id=row.project_id,
        job_type=JobType(row.job_type),
        input_json=row.input_json,
        status=row.status,
        result_json=row.result_json,
        error_code=row.error_code,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class SqlJobRepository(JobRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, job: ResearchJob) -> ResearchJob:
        self._session.add(
            ResearchJobRow(
                id=job.id,
                project_id=job.project_id,
                job_type=job.job_type.value,
                status=job.status,
                input_json=job.input_json,
                created_at=job.created_at,
                updated_at=job.updated_at,
            )
        )
        self._session.commit()
        return job

    def save(self, job: ResearchJob) -> ResearchJob:
        row = self._session.get(ResearchJobRow, job.id)
        if row is None:
            raise LookupError(f"Job not found: {job.id}")
        row.status = job.status
        row.result_json = job.result_json
        row.error_code = job.error_code
        row.updated_at = datetime.now(UTC)
        self._session.commit()
        return job

    def get(self, job_id: UUID) -> ResearchJob | None:
        row = self._session.get(ResearchJobRow, job_id)
        return _to_domain(row) if row is not None else None

    def get_for_project(self, project_id: UUID, job_id: UUID) -> ResearchJob | None:
        job = self.get(job_id)
        return job if job is not None and job.project_id == project_id else None
