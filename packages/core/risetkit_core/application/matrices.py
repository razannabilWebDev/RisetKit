"""Literature matrix use cases."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from risetkit_core.application.matrix_export import export_csv, export_markdown
from risetkit_core.domain.document import DocumentChunk, Evidence
from risetkit_core.domain.matrix import LiteratureMatrix
from risetkit_core.ports.repositories import (
    DocumentRepository,
    EvidenceRepository,
    MatrixRepository,
)


class MatrixGenerator(Protocol):
    def generate(
        self,
        *,
        project_id: UUID,
        title: str,
        sources: list[tuple[str, str, str, list[tuple[Evidence, DocumentChunk]]]],
        model: str,
    ) -> LiteratureMatrix: ...


class MatrixService:
    """Generate, edit and export an evidence-backed literature matrix."""

    def __init__(
        self,
        matrices: MatrixRepository,
        documents: DocumentRepository,
        evidence: EvidenceRepository,
        generator: MatrixGenerator,
        model: str,
    ) -> None:
        self._matrices = matrices
        self._documents = documents
        self._evidence = evidence
        self._generator = generator
        self._model = model

    def generate(
        self, project_id: UUID, title: str, source_ids: list[str]
    ) -> LiteratureMatrix:
        """Generate a matrix from evidence belonging to selected sources."""
        if not title.strip():
            raise ValueError("Matrix title must not be empty")
        if not source_ids:
            raise ValueError("Select at least one source")

        all_evidence = [
            item
            for item in self._evidence.list_for_project(project_id)
            if item.document_id is not None
        ]
        sources: list[tuple[str, str, str, list[tuple[Evidence, DocumentChunk]]]] = []
        for source_id in source_ids:
            matching = [e for e in all_evidence if str(e.document_id) == source_id]
            passages = []
            for item in matching:
                chunk = self._documents.get_chunk(item.document_id, item.chunk_id)
                if chunk is not None:
                    passages.append((item, chunk))
            sources.append((source_id, source_id, "document", passages))

        matrix = self._generator.generate(
            project_id=project_id,
            title=title,
            sources=sources,
            model=self._model,
        )
        return self._matrices.add(matrix)

    def get(self, project_id: UUID, matrix_id: UUID) -> LiteratureMatrix | None:
        return self._matrices.get_for_project(project_id, matrix_id)

    def update_cell(
        self,
        project_id: UUID,
        matrix_id: UUID,
        source_id: str,
        field_name: str,
        value: str,
        evidence_ids: list[UUID] | None = None,
    ) -> LiteratureMatrix | None:
        matrix = self._matrices.get_for_project(project_id, matrix_id)
        if matrix is None:
            return None
        matrix.update_cell(source_id, field_name, value, evidence_ids)
        return self._matrices.save(matrix)

    def export(self, matrix: LiteratureMatrix, fmt: str) -> str:
        if fmt == "csv":
            return export_csv(matrix)
        if fmt == "md":
            return export_markdown(matrix)
        raise ValueError(f"Unsupported export format: {fmt!r}")
