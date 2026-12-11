import { useEffect, useState, type FormEvent } from "react";
import { Download, Pencil, Table2 } from "lucide-react";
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
    let active = true;
    listDocuments(project.id)
      .then((documents) => {
        if (active) setSources(documents.map((d) => d.id));
      })
      .catch((err: unknown) => {
        if (active && err instanceof Error) setError(err.message);
      });
    return () => {
      active = false;
    };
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
      <h2 className="rk-section-title">{strings.matrix.title}</h2>
      {!project && <p className="rk-empty">{strings.documents.selectProjectFirst}</p>}
      {project && (
        <>
          <form className="rk-form-row" onSubmit={handleGenerate}>
            <label className="rk-visually-hidden" htmlFor="matrix-title">
              {strings.matrix.nameLabel}
            </label>
            <input
              id="matrix-title"
              className="rk-input"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder={strings.matrix.namePlaceholder}
            />
            <button
              className="rk-btn rk-btn-primary"
              type="submit"
              disabled={busy || sources.length === 0}
            >
              <Table2 className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
              {busy ? strings.matrix.generating : strings.matrix.generate}
            </button>
          </form>
          {sources.length === 0 && (
            <p className="rk-alert rk-alert-info">{strings.matrix.noSources}</p>
          )}
          {error && <p className="rk-alert rk-alert-error" role="alert">{error}</p>}
          {notice && <p className="rk-alert rk-alert-success" role="status">{notice}</p>}
          {!matrix && <p className="rk-empty">{strings.matrix.empty}</p>}

          {matrix && (
            <>
              <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                <button className="rk-btn" type="button" onClick={() => handleExport("csv")}>
                  <Download className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
                  {strings.matrix.exportCsv}
                </button>
                <button className="rk-btn" type="button" onClick={() => handleExport("md")}>
                  <Download className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
                  {strings.matrix.exportMd}
                </button>
              </div>

              <div className="rk-table-wrap">
                <table className="rk-table">
                  <thead>
                    <tr>
                      <th scope="col">{strings.matrix.source}</th>
                      {FIELDS.map((field) => (
                        <th key={field} scope="col">
                          {field.charAt(0).toUpperCase() + field.slice(1)}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {matrix.rows.map((row) => (
                      <tr key={row.source_id}>
                        <th scope="row">{row.source_label}</th>
                        {FIELDS.map((field) => {
                          const cell = row.cells[field];
                          const key = `${row.source_id}:${field}`;
                          return (
                            <td key={field}>
                              {editing === key ? (
                                <div className="rk-cell-stack">
                                  <input
                                    aria-label={`${field} ${row.source_label}`}
                                    className="rk-input"
                                    value={draft}
                                    onChange={(event) => setDraft(event.target.value)}
                                  />
                                  <button
                                    className="rk-btn"
                                    type="button"
                                    disabled={busy}
                                    onClick={() => handleSave(row.source_id, field)}
                                  >
                                    {strings.matrix.save}
                                  </button>
                                </div>
                              ) : (
                                <div className="rk-cell-stack">
                                  <span>{cell?.value ?? "Not found in source"}</span>
                                  <span
                                    style={{ display: "flex", alignItems: "center", gap: 8 }}
                                  >
                                    {cell?.edited && (
                                      <span className="rk-badge rk-badge-warn">
                                        {strings.matrix.edited}
                                      </span>
                                    )}
                                    {cell && cell.evidence_ids.length > 0 && (
                                      <span className="rk-badge rk-badge-info">
                                        <span className="rk-badge-dot" aria-hidden="true" />
                                        {cell.evidence_ids.length} {strings.matrix.evidence}
                                      </span>
                                    )}
                                    <button
                                      className="rk-btn rk-btn-quiet rk-btn-icon"
                                      type="button"
                                      onClick={() => {
                                        setEditing(key);
                                        setDraft(cell?.value ?? "");
                                      }}
                                      aria-label={`${strings.matrix.edit} ${field}`}
                                    >
                                      <Pencil className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
                                    </button>
                                  </span>
                                </div>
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
