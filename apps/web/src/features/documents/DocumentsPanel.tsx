import { useEffect, useState, type ChangeEvent } from "react";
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

const statusColor = (status: DocumentInfo["status"]): string =>
  status === "ready"
    ? "var(--rk-success)"
    : status === "failed"
      ? "var(--rk-danger)"
      : "var(--rk-warning)";

export function DocumentsPanel({ strings, project }: DocumentsPanelProps) {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [selected, setSelected] = useState<DocumentInfo | null>(null);
  const [pages, setPages] = useState<DocumentPage[]>([]);
  const [showText, setShowText] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (!project) {
      setDocuments([]);
      return;
    }
    const controller = new AbortController();
    listDocuments(project.id)
      .then(setDocuments)
      .catch((err: unknown) => {
        if (err instanceof Error) setError(err.message);
      });
    return () => controller.abort();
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
    // Destructive action requires explicit confirmation (AGENTS.md §4).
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
      <h2 style={{ marginTop: 0 }}>{strings.documents.title}</h2>
      {!project && <p>{strings.documents.selectProjectFirst}</p>}
      {project && (
        <>
          <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 20 }}>
            <label htmlFor="pdf-upload" style={{ position: "absolute", left: -9999 }}>
              {strings.documents.uploadLabel}
            </label>
            <input id="pdf-upload" type="file" accept="application/pdf,.pdf" onChange={handleFile} />
            <span aria-live="polite" style={{ fontSize: 12, color: "var(--rk-text-muted)" }}>
              {uploading ? strings.documents.uploading : ""}
            </span>
          </div>
          {error && <p role="alert" style={{ color: "var(--rk-danger)" }}>{error}</p>}
          {notice && <p role="status" style={{ color: "var(--rk-success)" }}>{notice}</p>}
          {documents.length === 0 && <p>{strings.documents.empty}</p>}
          <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
            {documents.map((document) => (
              <li
                key={document.id}
                style={{
                  padding: 16,
                  marginBottom: 8,
                  background: "var(--rk-surface)",
                  border: "1px solid var(--rk-border)",
                  borderRadius: "var(--rk-radius-card)",
                }}
              >
                <strong>{document.original_filename}</strong>
                <p style={{ margin: "6px 0", fontSize: 12 }}>
                  <span style={{ color: statusColor(document.status) }}>
                    {statusLabel(document.status)}
                  </span>
                  {" · "}
                  {document.page_count ?? 0} {strings.documents.pages}
                  {" · "}
                  {(document.size_bytes / 1024).toFixed(0)} KB
                </p>
                {document.error_code && (
                  <p style={{ fontSize: 12, color: "var(--rk-danger)" }}>
                    {document.error_code}
                  </p>
                )}
                <div style={{ display: "flex", gap: 8 }}>
                  <button type="button" onClick={() => handleView(document)} style={button}>
                    {showText && selected?.id === document.id
                      ? strings.documents.hideText
                      : strings.documents.viewText}
                  </button>
                  <button type="button" onClick={() => handleDelete(document)} style={buttonDanger}>
                    {strings.documents.delete}
                  </button>
                </div>
                {showText && selected?.id === document.id && (
                  <div style={{ marginTop: 12 }}>
                    {pages.length === 0 && <p>{strings.documents.noText}</p>}
                    {pages.map((page) => (
                      <article key={page.id} style={{ marginBottom: 16 }}>
                        <h4 style={{ margin: "0 0 4px", fontSize: 13 }}>
                          {strings.documents.pages} {page.page_number}
                        </h4>
                        <pre
                          style={{
                            whiteSpace: "pre-wrap",
                            fontFamily: "inherit",
                            fontSize: 13,
                            lineHeight: 1.6,
                            margin: 0,
                            padding: 12,
                            background: "var(--rk-surface-muted)",
                            borderRadius: "var(--rk-radius-card)",
                          }}
                        >
                          {page.text}
                        </pre>
                      </article>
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

const button: React.CSSProperties = {
  padding: "6px 12px",
  borderRadius: "var(--rk-radius-control)",
  border: "1px solid var(--rk-border)",
  background: "var(--rk-surface-muted)",
  color: "var(--rk-text)",
  cursor: "pointer",
  font: "inherit",
};

const buttonDanger: React.CSSProperties = {
  ...button,
  color: "var(--rk-danger)",
};
