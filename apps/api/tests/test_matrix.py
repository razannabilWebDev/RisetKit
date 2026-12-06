"""Tests for matrix generation, editing and export."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID, uuid4

from pydantic import BaseModel
from risetkit_agent import MatrixExtractor, MatrixRowSchema, MatrixSchema
from risetkit_core.application import MatrixService
from risetkit_core.application.matrix_export import export_csv, export_markdown
from risetkit_core.domain.document import DocumentChunk, Evidence
from risetkit_core.domain.matrix import (
    NOT_FOUND,
    REQUIRED_FIELDS,
    LiteratureMatrix,
    MatrixRow,
)
from risetkit_core.ports.repositories import (
    EvidenceRepository,
    MatrixRepository,
)


class Provider:
    name = "fake"

    def __init__(self, output: MatrixSchema) -> None:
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
        return response_schema.model_validate(self._output.model_dump())


class Docs:
    def __init__(self, chunks: dict[UUID, DocumentChunk]) -> None:
        self.chunks = chunks

    def get_chunk(self, document_id: UUID, chunk_id: UUID) -> DocumentChunk | None:
        return self.chunks.get(chunk_id)


class EvRepo(EvidenceRepository):
    def __init__(self, items: list[Evidence]) -> None:
        self.items = items

    def add(self, evidence: Evidence) -> Evidence:
        self.items.append(evidence)
        return evidence

    def get_for_project(self, project_id: UUID, evidence_id: UUID) -> Evidence | None:
        return None

    def list_for_project(self, project_id: UUID) -> Sequence[Evidence]:
        return [e for e in self.items if e.project_id == project_id]


class MatRepo(MatrixRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, LiteratureMatrix] = {}

    def add(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        self.items[matrix.id] = matrix
        return matrix

    def get_for_project(
        self, project_id: UUID, matrix_id: UUID
    ) -> LiteratureMatrix | None:
        matrix = self.items.get(matrix_id)
        return matrix if matrix and matrix.project_id == project_id else None

    def save(self, matrix: LiteratureMatrix) -> LiteratureMatrix:
        self.items[matrix.id] = matrix
        return matrix


def _passage() -> tuple[UUID, UUID, Evidence, DocumentChunk]:
    pid, did, cid = uuid4(), uuid4(), uuid4()
    chunk = DocumentChunk(
        id=cid,
        page_number=1,
        chunk_index=0,
        text="Method: quasi-experimental. Sample: 120 students.",
        char_start=0,
        char_end=53,
    )
    ev = Evidence(
        project_id=pid,
        document_id=did,
        chunk_id=cid,
        page_number=1,
        quote="quasi-experimental",
        source_hash="a" * 64,
    )
    return pid, did, ev, chunk


def test_extractor_keeps_required_fields_and_validates_evidence() -> None:
    pid, did, ev, chunk = _passage()
    output = MatrixSchema(
        rows=[
            MatrixRowSchema(
                source_id=str(did),
                objective="Compare methods",
                method="quasi-experimental",
                sample="120 students",
                evidence_ids={"method": [str(ev.id)], "sample": [str(uuid4())]},
            )
        ]
    )
    extractor = MatrixExtractor(Provider(output))  # type: ignore[arg-type]
    matrix = extractor.generate(
        project_id=pid,
        title="Comparison",
        sources=[("Study A", str(did), "document", [(ev, chunk)])],
        model="fake",
    )
    row = matrix.rows[0]
    assert set(row.cells) == set(REQUIRED_FIELDS)
    assert row.cells["data"].value == NOT_FOUND
    assert row.cells["method"].evidence_ids == [ev.id]
    assert row.cells["method"].status == "verified"
    assert row.cells["sample"].evidence_ids == []
    assert row.cells["sample"].status == "unverified"


def test_user_edit_persists_and_is_marked() -> None:
    pid, did, ev, chunk = _passage()
    output = MatrixSchema(rows=[MatrixRowSchema(source_id=str(did))])
    service = MatrixService(
        MatRepo(),
        Docs({chunk.id: chunk}),
        EvRepo([ev]),
        MatrixExtractor(Provider(output)),  # type: ignore[arg-type]
        "fake",
    )
    matrix = service.generate(pid, "M", [str(did)])
    updated = service.update_cell(
        pid, matrix.id, str(did), "findings", "Significant effect"
    )
    assert updated is not None
    cell = updated.get_row(str(did)).cells["findings"]  # type: ignore[union-attr]
    assert cell.value == "Significant effect"
    assert cell.edited is True
    assert service.get(pid, matrix.id).get_row(str(did)).cells["findings"].edited  # type: ignore[union-attr]


def test_empty_value_becomes_explicit_not_found() -> None:
    matrix = LiteratureMatrix(
        project_id=uuid4(),
        title="M",
        rows=[MatrixRow(source_label="A", source_id="a", source_type="document")],
    )
    matrix.update_cell("a", "method", "   ")
    assert matrix.rows[0].cells["method"].value == NOT_FOUND


def test_csv_and_markdown_exports_are_valid_and_safe() -> None:
    pid, did, ev, chunk = _passage()
    output = MatrixSchema(
        rows=[
            MatrixRowSchema(
                source_id=str(did),
                objective="=FORMULA()",
                method="A | B",
                evidence_ids={"method": [str(ev.id)]},
            )
        ]
    )
    extractor = MatrixExtractor(Provider(output))  # type: ignore[arg-type]
    matrix = extractor.generate(
        project_id=pid,
        title="M | Demo",
        sources=[("A", str(did), "document", [(ev, chunk)])],
        model="fake",
    )
    csv_text = export_csv(matrix)
    md_text = export_markdown(matrix)
    assert "Source,Source ID,Type" in csv_text
    assert "'=FORMULA()" in csv_text  # neutralised
    assert "A \\| B" in md_text
    assert str(ev.id) in md_text


def test_matrix_repository_project_isolation() -> None:
    repo = MatRepo()
    matrix = LiteratureMatrix(project_id=uuid4(), title="M")
    repo.add(matrix)
    assert repo.get_for_project(uuid4(), matrix.id) is None
    assert repo.get_for_project(matrix.project_id, matrix.id) is not None
