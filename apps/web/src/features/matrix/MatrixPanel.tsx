import { useEffect, useState, type FormEvent } from "react";
import type { ShellStrings } from "../../i18n/en/shell";
import {
  exportMatrix,
  generateMatrix,
  listDocuments,
  updateMatrixCell,
  type LiteratureMatrix,
  type Project,
} from "../../lib/api";

const FIELDS = ["objective", "method", "sample", "data", "findings", "limitations"];

interface MatrixPanelProps {
  strings: ShellStrings;
  project: Project | null;
}

export function MatrixPanel({ strings, project }: MatrixPanelProps) {
  const [sources, setSources] = useState<string[]>([]);
  const [title, setTitle] = useState("");
  const [matrix, setMatrix] = useState<LiteratureMatrix | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!project) {
      setSources([]);
      return;
    }
    listDocuments(project.id)
      .then((documents) => setSources(documents.map((d) => d.id)))
      .catch((err: unknown) => {
        if (err instanceof Error) setError(err.message);
      });
  }, [project]);

  async function handleGenerate(event: FormEvent) {
    event.preventDefault();
    if (!project || !title.trim() || sources.length === 0) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      setMatrix(await generateMatrix(project.id, title.trim(), sources));
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setBusy(false);
    }
  }

  async function handleSave(sourceId: string, field: string) {
    if (!project || !matrix) return;
    setBusy(true);
    setError(null);
    try {
      setMatrix(
        await updateMatrixCell(project.id, matrix.id, sourceId, field, draft),
      );
      setEditing(null);
      setNotice(strings.matrix.save);
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setBusy(false);
    }
  }

  async function handleExport(format: "csv" | "md") {
    if (!project || !matrix) return;
    try {
      await exportMatrix(project.id, matrix.id, format);
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    }
  }

  return (
    <section aria-label={strings.matrix.title}>
      <h2 style={{ marginTop: 0 }}>{strings.matrix.title}</h2>
      {!project && <p>{strings.documents.selectProjectFirst}</p>}
      {project && (
        <>
          <form onSubmit={handleGenerate} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
            <label htmlFor="matrix-title" style={{ position: "absolute", left: -9999 }}>
              {strings.matrix.nameLabel}
            </label>
            <input
              id="matrix-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder={strings.matrix.namePlaceholder}
              style={{
                flex: 1,
                padding: "8px 12px",
                borderRadius: "var(--rk-radius-control)",
                border: "1px solid var(--rk-border)",
                background: "var(--rk-surface)",
                color: "var(--rk-text)",
                font: "inherit",
              }}
            />
            <button type="submit" disabled={busy || sources.length === 0} style={primary}>
              {busy ? strings.matrix.generating : strings.matrix.generate}
            </button>
          </form>
          {sources.length === 0 && <p>{strings.matrix.noSources}</p>}
          {error && <p role="alert" style={{ color: "var(--rk-danger)" }}>{error}</p>}
          {notice && <p role="status" style={{ color: "var(--rk-success)" }}>{notice}</p>}
          {!matrix && <p>{strings.matrix.empty}</p>}

          {matrix && (
            <>
              <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                <button type="button" onClick={() => handleExport("csv")} style={secondary}>
                  {strings.matrix.exportCsv}
                </button>
                <button type="button" onClick={() => handleExport("md")} style={secondary}>
                  {strings.matrix.exportMd}
                </button>
              </div>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead>
                    <tr>
                      <th style={{ textAlign: "left", borderBottom: "2px solid var(--rk-border)", padding: 8 }}>
                        {strings.matrix.source}
                      </th>
                      {FIELDS.map((field) => (
                        <th key={field} style={{ textAlign: "left", borderBottom: "2px solid var(--rk-border)", padding: 8 }}>
                          {field}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {matrix.rows.map((row) => (
                      <tr key={row.source_id}>
                        <td style={{ padding: 8, borderBottom: "1px solid var(--rk-border)", verticalAlign: "top" }}>
                          {row.source_label}
                        </td>
                        {FIELDS.map((field) => {
                          const cell = row.cells[field];
                          const key = `${row.source_id}:${field}`;
                          return (
                            <td key={field} style={{ padding: 8, borderBottom: "1px solid var(--rk-border)", verticalAlign: "top", minWidth: 160 }}>
                              {editing === key ? (
                                <>
                                  <input
                                    aria-label={`${field} ${row.source_label}`}
                                    value={draft}
                                    onChange={(event) => setDraft(event.target.value)}
                                    style={{ width: "100%", padding: 4, border: "1px solid var(--rk-border)", borderRadius: 4 }}
                                  />
                                  <button type="button" disabled={busy} onClick={() => handleSave(row.source_id, field)} style={secondary}>
                                    {strings.matrix.save}
                                  </button>
                                </>
                              ) : (
                                <>
                                  <span>{cell?.value ?? "Not found in source"}</span>
                                  {cell?.edited && (
                                    <span style={{ marginLeft: 4, color: "var(--rk-warning)", fontSize: 11 }}>
                                      ({strings.matrix.edited})
                                    </span>
                                  )}
                                  {cell && cell.evidence_ids.length > 0 && (
                                    <span style={{ display: "block", color: "var(--rk-info)", fontSize: 11 }}>
                                      {cell.evidence_ids.length} {strings.matrix.evidence}
                                    </span>
                                  )}
                                  <button
                                    type="button"
                                    onClick={() => {
                                      setEditing(key);
                                      setDraft(cell?.value ?? "");
                                    }}
                                    style={{ ...secondary, marginTop: 4, fontSize: 11 }}
                                  >
                                    {strings.matrix.edit}
                                  </button>
                                </>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </>
      )}
    </section>
  );
}

const primary: React.CSSProperties = {
  padding: "8px 16px",
  borderRadius: "var(--rk-radius-control)",
  border: "none",
  background: "var(--rk-primary)",
  color: "#fff",
  cursor: "pointer",
  font: "inherit",
};

const secondary: React.CSSProperties = {
  padding: "6px 12px",
  borderRadius: "var(--rk-radius-control)",
  border: "1px solid var(--rk-border)",
  background: "var(--rk-surface-muted)",
  color: "var(--rk-text)",
  cursor: "pointer",
  font: "inherit",
};
