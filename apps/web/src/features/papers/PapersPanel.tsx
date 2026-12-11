import type { ShellStrings } from "../../i18n/en/shell";
import type { Paper } from "../../lib/api";

interface PapersPanelProps {
  strings: ShellStrings;
  papers: Paper[];
}

export function PapersPanel({ strings, papers }: PapersPanelProps) {
  return (
    <section aria-label={strings.literature.savedPapers}>
      <h3 className="rk-h3">{strings.literature.savedPapers}</h3>
      {papers.length === 0 && (
        <p className="rk-empty">{strings.literature.noSavedPapers}</p>
      )}
      <ul className="rk-list">
        {papers.map((paper) => (
          <li key={paper.id} className="rk-list-row" style={{ padding: "12px 16px" }}>
            <span className="rk-row-title">{paper.title}</span>
            <span className="rk-row-meta">
              {[paper.authors.join(", "), paper.year, paper.doi]
                .filter(Boolean)
                .join(" · ")}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
