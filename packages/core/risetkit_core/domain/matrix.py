"""Literature matrix domain objects.

A matrix is an editable, evidence-backed comparison. Missing information is
stored as the explicit value ``NOT_FOUND`` — never guessed. User edits are
marked so the UI can distinguish them from AI-extracted values.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field as dc_field
from datetime import UTC, datetime
from uuid import UUID, uuid4

NOT_FOUND = "Not found in source"

REQUIRED_FIELDS = (
    "objective",
    "method",
    "sample",
    "data",
    "findings",
    "limitations",
)


@dataclass(slots=True)
class MatrixCell:
    """One field of one source, with optional evidence references."""

    field: str
    value: str
    evidence_ids: list[UUID] = dc_field(default_factory=list)
    status: str = "verified"
    edited: bool = False

    def __post_init__(self) -> None:
        if self.field not in REQUIRED_FIELDS:
            raise ValueError(f"Unknown matrix field: {self.field!r}")
        if not self.value.strip():
            self.value = NOT_FOUND


@dataclass(slots=True)
class MatrixRow:
    """A source (paper or document) compared in the matrix."""

    source_label: str
    source_id: str
    source_type: str
    cells: dict[str, MatrixCell] = dc_field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.source_label.strip():
            raise ValueError("Matrix row needs a source label")

    def set_cell(self, cell: MatrixCell) -> None:
        self.cells[cell.field] = cell

    def ensure_required_fields(self) -> None:
        for field_name in REQUIRED_FIELDS:
            if field_name not in self.cells:
                self.cells[field_name] = MatrixCell(field=field_name, value=NOT_FOUND)


@dataclass(slots=True)
class LiteratureMatrix:
    project_id: UUID
    title: str
    rows: list[MatrixRow] = dc_field(default_factory=list)
    id: UUID = dc_field(default_factory=uuid4)
    created_at: datetime = dc_field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = dc_field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Matrix title must not be empty")
        for row in self.rows:
            row.ensure_required_fields()

    def get_row(self, source_id: str) -> MatrixRow | None:
        return next((row for row in self.rows if row.source_id == source_id), None)

    def update_cell(
        self,
        source_id: str,
        field_name: str,
        value: str,
        evidence_ids: list[UUID] | None = None,
    ) -> MatrixCell:
        """Persist a user edit. Missing values become explicit NOT_FOUND."""
        row = self.get_row(source_id)
        if row is None:
            raise LookupError(f"Matrix row not found: {source_id}")
        cell = row.cells.get(field_name)
        if cell is None:
            cell = MatrixCell(field=field_name, value=value)
            row.set_cell(cell)
        else:
            cell.value = value.strip() or NOT_FOUND
        if evidence_ids is not None:
            cell.evidence_ids = list(evidence_ids)
        cell.edited = True
        self.updated_at = datetime.now(UTC)
        return cell
