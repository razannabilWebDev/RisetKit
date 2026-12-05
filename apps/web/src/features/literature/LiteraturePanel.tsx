import { useState, type FormEvent } from "react";
import type { ShellStrings } from "../../i18n/en/shell";
import {
  listProjectPapers,
  savePaper,
  searchLiterature,
  type Paper,
  type PaperSearchResult,
  type Project,
} from "../../lib/api";
import { PapersPanel } from "../papers/PapersPanel";

interface LiteraturePanelProps {
  strings: ShellStrings;
  project: Project | null;
  papers: Paper[];
  onPapersChange: (papers: Paper[]) => void;
}

export function LiteraturePanel({
  strings,
  project,
  papers,
  onPapersChange,
}: LiteraturePanelProps) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<PaperSearchResult[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [searching, setSearching] = useState(false);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  async function handleSearch(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;
    setSearching(true);
    setError(null);
    setNotice(null);
    try {
      const page = await searchLiterature(query.trim());
      setResults(page.results);
      if (page.results.length === 0) setNotice(strings.literature.noResults);
    } catch (err) {
      setResults([]);
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setSearching(false);
    }
  }

  async function handleSave(paper: PaperSearchResult) {
    if (!project) {
      setError(strings.literature.selectProjectFirst);
      return;
    }
    setSavingId(paper.source_id);
    setError(null);
    setNotice(null);
    try {
      const result = await savePaper(project.id, paper);
      setNotice(
        result.duplicate
          ? strings.literature.duplicateSaved
          : strings.literature.saved,
      );
      onPapersChange(await listProjectPapers(project.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setSavingId(null);
    }
  }

  return (
    <section aria-label={strings.nav.literature}>
      <h2 style={{ marginTop: 0 }}>{strings.nav.literature}</h2>
      <p style={{ color: "var(--rk-text-muted)", marginTop: 0 }}>
        {project
          ? `${strings.literature.activeProject} ${project.name}`
          : strings.literature.selectProjectFirst}
      </p>

      <form onSubmit={handleSearch} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <label htmlFor="literature-query" style={{ position: "absolute", left: -9999 }}>
          {strings.literature.searchLabel}
        </label>
        <input
          id="literature-query"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={strings.literature.searchPlaceholder}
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
        <button type="submit" disabled={searching} style={primaryButton}>
          {searching ? strings.literature.searching : strings.literature.search}
        </button>
      </form>

      {error && <p role="alert" style={{ color: "var(--rk-danger)" }}>{error}</p>}
      {notice && <p role="status" style={{ color: "var(--rk-success)" }}>{notice}</p>}

      <ul style={{ listStyle: "none", margin: "0 0 32px", padding: 0 }}>
        {results.map((paper) => (
          <li
            key={`${paper.source}:${paper.source_id}`}
            style={{
              padding: 16,
              marginBottom: 8,
              background: "var(--rk-surface)",
              border: "1px solid var(--rk-border)",
              borderRadius: "var(--rk-radius-card)",
            }}
          >
            <strong>{paper.title}</strong>
            <p style={{ margin: "6px 0", fontSize: 12, color: "var(--rk-text-muted)" }}>
              {[paper.authors.join(", "), paper.year, paper.venue, paper.doi]
                .filter(Boolean)
                .join(" · ")}
            </p>
            <p style={{ margin: "6px 0", fontSize: 12 }}>
              <span style={{ color: "var(--rk-info)" }}>{paper.source}</span>
              {" · "}
              {strings.literature.completeness}:{" "}
              {Math.round(paper.metadata_completeness * 100)}%
            </p>
            <button
              type="button"
              disabled={!project || savingId === paper.source_id}
              onClick={() => handleSave(paper)}
              style={secondaryButton}
            >
              {strings.literature.save}
            </button>
          </li>
        ))}
      </ul>

      {project && (
        <PapersPanel strings={strings} papers={papers} />
      )}
    </section>
  );
}

const primaryButton: React.CSSProperties = {
  padding: "8px 16px",
  borderRadius: "var(--rk-radius-control)",
  border: "none",
  background: "var(--rk-primary)",
  color: "#fff",
  cursor: "pointer",
  font: "inherit",
};

const secondaryButton: React.CSSProperties = {
  padding: "6px 12px",
  borderRadius: "var(--rk-radius-control)",
  border: "1px solid var(--rk-border)",
  background: "var(--rk-surface-muted)",
  color: "var(--rk-text)",
  cursor: "pointer",
  font: "inherit",
};
