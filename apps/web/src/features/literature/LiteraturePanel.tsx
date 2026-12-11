import { useState, type FormEvent } from "react";
import { Search } from "lucide-react";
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
      <h2 className="rk-section-title">{strings.nav.literature}</h2>
      <p className="rk-meta" style={{ marginTop: -8, marginBottom: 20 }}>
        {project
          ? `${strings.literature.activeProject} ${project.name}`
          : strings.literature.selectProjectFirst}
      </p>

      <form className="rk-form-row" onSubmit={handleSearch}>
        <label className="rk-visually-hidden" htmlFor="literature-query">
          {strings.literature.searchLabel}
        </label>
        <input
          id="literature-query"
          className="rk-input"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={strings.literature.searchPlaceholder}
        />
        <button className="rk-btn rk-btn-primary" type="submit" disabled={searching}>
          <Search className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
          {searching ? strings.literature.searching : strings.literature.search}
        </button>
      </form>

      {error && <p className="rk-alert rk-alert-error" role="alert">{error}</p>}
      {notice && <p className="rk-alert rk-alert-info" role="status">{notice}</p>}

      {searching && (
        <div style={{ maxWidth: 480 }}>
          <div className="rk-skeleton" style={{ marginBottom: 8 }} />
          <div className="rk-skeleton" style={{ width: "70%" }} />
        </div>
      )}

      {!searching && results.length > 0 && (
        <ul className="rk-list" style={{ marginBottom: 32 }}>
          {results.map((paper) => (
            <li key={`${paper.source}:${paper.source_id}`} className="rk-list-row">
              <div style={{ display: "flex", justifyContent: "space-between", gap: 16 }}>
                <div style={{ minWidth: 0 }}>
                  <span className="rk-row-title">{paper.title}</span>
                  <span className="rk-row-meta">
                    {[paper.authors.join(", "), paper.year, paper.venue]
                      .filter(Boolean)
                      .join(" · ")}
                  </span>
                  {paper.doi && <span className="rk-row-meta rk-mono">{paper.doi}</span>}
                </div>
                <div style={{ flex: "0 0 auto", display: "grid", gap: 8, justifyItems: "end" }}>
                  <span className="rk-badge rk-badge-info">{paper.source}</span>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div
                      className="rk-meter"
                      role="meter"
                      aria-valuenow={Math.round(paper.metadata_completeness * 100)}
                      aria-valuemin={0}
                      aria-valuemax={100}
                    >
                      <div
                        className="rk-meter-fill"
                        style={{ width: `${paper.metadata_completeness * 100}%` }}
                      />
                    </div>
                    <span className="rk-meta">
                      {Math.round(paper.metadata_completeness * 100)}
                    </span>
                  </div>
                  <button
                    type="button"
                    className="rk-btn"
                    disabled={!project || savingId === paper.source_id}
                    onClick={() => handleSave(paper)}
                  >
                    {strings.literature.save}
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}

      {project && <PapersPanel strings={strings} papers={papers} />}
    </section>
  );
}
