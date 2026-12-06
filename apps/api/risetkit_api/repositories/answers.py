"""SQLAlchemy implementation of ``AnswerRepository``."""

from __future__ import annotations

from datetime import UTC, datetime

from risetkit_core.domain.answer import ResearchAnswer
from risetkit_core.ports.repositories import AnswerRepository
from sqlalchemy.orm import Session

from risetkit_api.db.models import ResearchAnswerRow


class SqlAnswerRepository(AnswerRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, answer: ResearchAnswer, question: str) -> ResearchAnswer:
        self._session.add(
            ResearchAnswerRow(
                id=answer.id,
                project_id=answer.project_id,
                question=question,
                answer_json={
                    "answer": answer.answer,
                    "claims": [
                        {
                            "text": c.text,
                            "status": c.status.value,
                            "evidence_ids": [str(e) for e in c.evidence_ids],
                        }
                        for c in answer.claims
                    ],
                    "limitations": answer.limitations,
                    "abstained": answer.abstained,
                },
                provider=answer.provider,
                model=answer.model,
                abstained=answer.abstained,
                created_at=datetime.now(UTC),
            )
        )
        self._session.commit()
        return answer
