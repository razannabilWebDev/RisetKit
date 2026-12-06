"""Question-answering use case.

Core coordinates retrieval + bounded runner + persistence. The actual agent
implementation is injected, keeping the dependency direction core ← agent.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from risetkit_core.domain.answer import ResearchAnswer
from risetkit_core.domain.document import DocumentChunk, Evidence
from risetkit_core.ports.repositories import (
    AnswerRepository,
    DocumentRepository,
    EvidenceRepository,
)


class QARunner(Protocol):
    def run(
        self,
        *,
        question: str,
        project_id: UUID,
        passages: list[tuple[Evidence, DocumentChunk]],
        model: str,
    ) -> ResearchAnswer: ...


class QAService:
    """Retrieve project-scoped evidence, run the agent, persist the result."""

    def __init__(
        self,
        documents: DocumentRepository,
        evidence: EvidenceRepository,
        answers: AnswerRepository,
        runner: QARunner,
        model: str,
    ) -> None:
        self._documents = documents
        self._evidence = evidence
        self._answers = answers
        self._runner = runner
        self._model = model

    def ask(self, project_id: UUID, question: str) -> ResearchAnswer:
        if not question.strip():
            raise ValueError("Question must not be empty")

        passages: list[tuple[Evidence, DocumentChunk]] = []
        for item in self._evidence.list_for_project(project_id):
            chunk = self._documents.get_chunk(item.document_id, item.chunk_id)
            if chunk is not None:
                passages.append((item, chunk))

        answer = self._runner.run(
            question=question,
            project_id=project_id,
            passages=passages,
            model=self._model,
        )
        return self._answers.add(answer, question)
