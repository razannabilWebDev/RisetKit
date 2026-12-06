"""Matrix exporters. Pure functions, framework-free."""

from __future__ import annotations

import csv
import io

from risetkit_core.domain.matrix import REQUIRED_FIELDS, LiteratureMatrix

_UNSAFE_PREFIXES = ("=", "+", "-", "@")


def _safe_csv(value: str) -> str:
    """Neutralise spreadsheet formula injection in untrusted extracted text."""
    if value.startswith(_UNSAFE_PREFIXES):
        return "'" + value
    return value


def export_csv(matrix: LiteratureMatrix) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["Source", "Source ID", "Type", *REQUIRED_FIELDS, "Edited"])
    for row in matrix.rows:
        values = [_safe_csv(row.source_label), row.source_id, row.source_type]
        for field_name in REQUIRED_FIELDS:
            cell = row.cells.get(field_name)
            values.append(_safe_csv(cell.value) if cell else "Not found in source")
        values.append("yes" if any(c.edited for c in row.cells.values()) else "no")
        writer.writerow(values)
    return buffer.getvalue()


def _md(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def export_markdown(matrix: LiteratureMatrix) -> str:
    lines = [f"# {matrix.title}", ""]
    header = ["Source", *REQUIRED_FIELDS]
    lines.append("| " + " | ".join(header) + " |")
    lines.append("| " + " | ".join("---" for _ in header) + " |")
    for row in matrix.rows:
        cells = [_md(row.source_label)]
        for field_name in REQUIRED_FIELDS:
            cell = row.cells.get(field_name)
            text = _md(cell.value) if cell else "Not found in source"
            if cell and cell.evidence_ids:
                text += f" ({', '.join(str(e) for e in cell.evidence_ids)})"
            if cell and cell.edited:
                text += " [edited]"
            cells.append(text)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
