import { useEffect, useState, type ChangeEvent } from "react";
import { Eye, FileText, Trash2 } from "lucide-react";
import type { ShellStrings } from "../../i18n/en/shell";
import {
  deleteDocument,
  documentPages,
  listDocuments,
  uploadDocument,
  type DocumentInfo,
  type DocumentPage,
  type Project,
} from "../../lib/api";

interface DocumentsPanelProps {
  strings: ShellStrings;
  project: Project | null;
}

const statusTone = (status: DocumentInfo["status"]): string =>
  status === "ready"
    ? "rk-badge-ok"
    : status === "failed"
      ? "rk-badge-error"
      : "rk-badge-warn";

export function DocumentsPanel({ strings, project }: DocumentsPanelProps) {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [selected, setSelected] = useState<DocumentInfo | null>(null);
  const [pages, setPages] = useState<DocumentPage[]>([]);
  const [showText, setShowText] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!project) {
      setDocuments([]);
      setLoading(false);
      return;
    }
    let active = true;
    setLoading(true);
    listDocuments(project.id)
      .then((items) => {
        if (active) setDocuments(items);
      })
      .catch((err: unknown) => {
        if (active && err instanceof Error) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [project]);

  async function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!project || !file) return;
    setUploading(true);
    setError(null);
    setNotice(null);
    try {
      const document = await uploadDocument(project.id, file);
      setDocuments((current) => [document, ...current]);
      setNotice(strings.documents.uploaded);
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  async function handleView(document: DocumentInfo) {
    if (!project) return;
    setError(null);
    try {
      setPages(await documentPages(project.id, document.id));
      setSelected(document);
      setShowText(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    }
  }

  async function handleDelete(document: DocumentInfo) {
    if (!project) return;
    if (!window.confirm(`${strings.documents.delete}: ${document.original_filename}?`)) {
      return;
    }
    try {
      await deleteDocument(project.id, document.id);
      setDocuments((current) => current.filter((d) => d.id !== document.id));
      if (selected?.id === document.id) {
        setSelected(null);
        setPages([]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    }
  }

  const statusLabel = (status: DocumentInfo["status"]): string =>
    status === "ready"
      ? strings.documents.ready
      : status === "failed"
        ? strings.documents.failed
        : status === "processing"
          ? strings.documents.processing
          : strings.documents.queued;

  return (
    <section aria-label={strings.nav.documents}>
      <h2 className="rk-section-title">{strings.documents.title}</h2>
      {!project && <p className="rk-empty">{strings.documents.selectProjectFirst}</p>}
      {project && (
        <>
          <div className="rk-form-row">
            <input
              id="pdf-upload"
              className="rk-visually-hidden"
              type="file"
              accept="application/pdf,.pdf"
              onChange={handleFile}
            />
            <label className="rk-btn" htmlFor="pdf-upload">
              <FileText className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
              {uploading ? strings.documents.uploading : strings.documents.uploadLabel}
            </label>
            <span className="rk-meta" aria-live="polite">
              {uploading ? strings.documents.uploading : ""}
            </span>
          </div>
          {error && <p className="rk-alert rk-alert-error" role="alert">{error}</p>}
          {notice && <p className="rk-alert rk-alert-success" role="status">{notice}</p>}
          {loading && <div className="rk-skeleton" style={{ maxWidth: 360, marginBottom: 8 }} />}
          {!loading && documents.length === 0 && (
            <p className="rk-empty">{strings.documents.empty}</p>
          )}

          <ul className="rk-list">
            {documents.map((document) => (
              <li key={document.id} className="rk-list-row">
                <div style={{ display: "flex", justifyContent: "space-between", gap: 16 }}>
                  <div style={{ minWidth: 0 }}>
                    <span className="rk-row-title">
                      <FileText
                        className="rk-nav-icon" size={16}
                        strokeWidth={1.5}
                        aria-hidden="true"
                        style={{ display: "inline", verticalAlign: "-3px", marginRight: 8 }}
                      />
                      {document.original_filename}
                    </span>
                    <span className="rk-row-meta">
                      <span className={`rk-badge ${statusTone(document.status)}`}>
                        <span className="rk-badge-dot" aria-hidden="true" />
                        {statusLabel(document.status)}
                      </span>
                      {"  "}
                      {document.page_count ?? 0} {strings.documents.pages}
                      {" · "}
                      <span className="rk-mono">
                        {(document.size_bytes / 1024).toFixed(0)} KB
                      </span>
                    </span>
                    {document.error_code && (
                      <span className="rk-row-meta" style={{ color: "var(--rk-danger)" }}>
                        {document.error_code}
                      </span>
                    )}
                  </div>
                  <div style={{ display: "flex", gap: 8, flex: "0 0 auto" }}>
                    <button
                      className="rk-btn"
                      type="button"
                      onClick={() => handleView(document)}
                      aria-expanded={showText && selected?.id === document.id}
                    >
                      <Eye className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
                      {showText && selected?.id === document.id
                        ? strings.documents.hideText
                        : strings.documents.viewText}
                    </button>
                    <button
                      className="rk-btn rk-btn-danger rk-btn-icon"
                      type="button"
                      onClick={() => handleDelete(document)}
                      aria-label={strings.documents.delete}
                      title={strings.documents.delete}
                    >
                      <Trash2 className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
                    </button>
                  </div>
                </div>

                {showText && selected?.id === document.id && (
                  <div style={{ marginTop: 16 }}>
                    {pages.length === 0 && <p className="rk-meta">{strings.documents.noText}</p>}
                    {pages.map((page) => (
                      <div key={page.id} className="rk-page-block">
                        <h4>
                          {strings.documents.pages} {page.page_number}
                        </h4>
                        <pre className="rk-page-text">{page.text}</pre>
                      </div>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
