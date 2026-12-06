"""Agent and Q&A service tests: evidence validation and abstention."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID, uuid4

import pytest
from pydantic import BaseModel
from risetkit_agent import EvidenceGroundedQA
from risetkit_agent.schemas.answer import AnswerSchema, ClaimSchema
from risetkit_core.application import QAService
from risetkit_core.domain.answer import ResearchAnswer
from risetkit_core.domain.document import Document, DocumentChunk, Evidence
from risetkit_core.ports.repositories import AnswerRepository


class EmitProvider:
    """Provider that returns a configured AnswerSchema."""

    name = "fake-emit"

    def __init__(self, output: AnswerSchema) -> None:
        self._output = output

    def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
        temperature: float = 0.0,
        max_output_tokens: int | None = None,
        timeout: float = 30.0,
    ) -> BaseModel:
        assert "server-issued" in user_prompt
        return response_schema.model_validate(self._output.model_dump())


class Docs:
    def __init__(self, chunks: dict[UUID, DocumentChunk]) -> None:
        self.chunks = chunks

    def get_chunk(self, document_id: UUID, chunk_id: UUID) -> DocumentChunk | None:
        return self.chunks.get(chunk_id)

    def get_for_project(self, project_id: UUID, document_id: UUID) -> Document | None:
        return Document(
            project_id=project_id,
            original_filename="x.pdf",
            storage_key="k/x.pdf",
            sha256="a" * 64,
            mime_type="application/pdf",
            size_bytes=1,
        )


class EvidenceRepo:
    def __init__(self, items: list[Evidence]) -> None:
        self.items = items

    def list_for_project(self, project_id: UUID) -> Sequence[Evidence]:
        return [e for e in self.items if e.project_id == project_id]

    def get_for_project(self, project_id: UUID, evidence_id: UUID) -> Evidence | None:
        return next(
            (
                e
                for e in self.items
                if e.id == evidence_id and e.project_id == project_id
            ),
            None,
        )

    def add(self, evidence: Evidence) -> Evidence:
        self.items.append(evidence)
        return evidence


class Answers(AnswerRepository):
    def __init__(self) -> None:
        self.saved: list[tuple[ResearchAnswer, str]] = []

    def add(self, answer: ResearchAnswer, question: str) -> ResearchAnswer:
        self.saved.append((answer, question))
        return answer


def _fixture() -> tuple[UUID, UUID, Evidence, DocumentChunk]:
    project_id, document_id, chunk_id = uuid4(), uuid4(), uuid4()
    chunk = DocumentChunk(
        id=chunk_id,
        page_number=2,
        chunk_index=0,
        text="The study used a quasi-experimental design with 120 students.",
        char_start=0,
        char_end=63,
    )
    evidence = Evidence(
        project_id=project_id,
        document_id=document_id,
        chunk_id=chunk_id,
        page_number=2,
        quote="quasi-experimental design",
        source_hash="a" * 64,
    )
    return project_id, document_id, evidence, chunk


def test_valid_evidence_id_is_accepted() -> None:
    project_id, _, evidence, chunk = _fixture()
    output = AnswerSchema(
        answer="The study used a quasi-experimental design.",
        claims=[
            ClaimSchema(
                text="The study used a quasi-experimental design.",
                evidence_ids=[str(evidence.id)],
            )
        ],
        limitations=[],
    )
    runner = EvidenceGroundedQA(EmitProvider(output))
    answer = runner.run(
        question="What design was used?",
        project_id=project_id,
        passages=[(evidence, chunk)],
        model="fake",
    )
    assert answer.abstained is False
    assert answer.claims[0].evidence_ids == [evidence.id]
    assert answer.claims[0].status.value == "verified"


def test_fabricated_evidence_id_is_discarded_and_answer_abstains() -> None:
    project_id, _, evidence, chunk = _fixture()
    output = AnswerSchema(
        answer="Fabricated claim.",
        claims=[ClaimSchema(text="Fabricated claim.", evidence_ids=[str(uuid4())])],
        limitations=[],
    )
    runner = EvidenceGroundedQA(EmitProvider(output))
    answer = runner.run(
        question="What design?",
        project_id=project_id,
        passages=[(evidence, chunk)],
        model="fake",
    )
    assert answer.abstained is True
    assert answer.answer == ""
    assert answer.claims[0].evidence_ids == []
    assert any("invalid" in item for item in answer.limitations)


def test_no_passages_abstains_without_model_call() -> None:
    class NoCallProvider:
        name = "no-call"

        def generate_structured(self, **kwargs: object) -> BaseModel:
            raise AssertionError("Provider must not be called without evidence")

    runner = EvidenceGroundedQA(NoCallProvider())  # type: ignore[arg-type]
    answer = runner.run(
        question="Anything?",
        project_id=uuid4(),
        passages=[],
        model="fake",
    )
    assert answer.abstained is True
    assert "No document passages" in answer.limitations[0]


def test_qa_service_retrieves_scoped_evidence_and_persists() -> None:
    project_id, _, evidence, chunk = _fixture()
    docs = Docs({chunk.id: chunk})
    ev_repo = EvidenceRepo([evidence])
    answers = Answers()
    output = AnswerSchema(
        answer="Quasi-experimental.",
        claims=[
            ClaimSchema(text="Quasi-experimental.", evidence_ids=[str(evidence.id)])
        ],
    )
    runner = EvidenceGroundedQA(EmitProvider(output))
    service = QAService(docs, ev_repo, answers, runner, "fake")

    result = service.ask(project_id, "What design?")
    assert result.abstained is False
    assert answers.saved[0][1] == "What design?"

    # Another project sees no evidence → abstains.
    other = service.ask(uuid4(), "What design?")
    assert other.abstained is True


def test_step_budget_is_enforced() -> None:
    output = AnswerSchema(answer="ok")
    runner = EvidenceGroundedQA(EmitProvider(output), max_steps=0)
    with pytest.raises(RuntimeError, match="step budget"):
        runner.run(question="x", project_id=uuid4(), passages=[], model="fake")
