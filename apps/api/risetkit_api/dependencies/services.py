"""Compose application services from infrastructure repositories."""

from __future__ import annotations

from fastapi import Depends
from risetkit_core.application import PaperService, ProjectService
from sqlalchemy.orm import Session

from risetkit_api.db import get_session
from risetkit_api.repositories import SqlPaperRepository, SqlProjectRepository


def get_project_service(
    session: Session = Depends(get_session),
) -> ProjectService:
    return ProjectService(SqlProjectRepository(session))


def get_paper_service(session: Session = Depends(get_session)) -> PaperService:
    return PaperService(SqlPaperRepository(session), SqlProjectRepository(session))
