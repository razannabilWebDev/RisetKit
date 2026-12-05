import type { ShellStrings } from "../../i18n/en/shell";
import type { Paper } from "../../lib/api";

interface PapersPanelProps {
  strings: ShellStrings;
  papers: Paper[];
}

export function PapersPanel({ strings, papers }: PapersPanelProps) {
  return (
    <div>
      <h3>{strings.literature.savedPapers}</h3>
      {papers.length === 0 && <p>{strings.literature.noSavedPapers}</p>}
      <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
        {papers.map((paper) => (
          <li
            key={paper.id}
            style={{
              padding: 12,
              marginBottom: 6,
              borderBottom: "1px solid var(--rk-border)",
            }}
          >
            <strong>{paper.title}</strong>
            <span style={{ display: "block", fontSize: 12, color: "var(--rk-text-muted)" }}>
              {[paper.authors.join(", "), paper.year, paper.doi]
                .filter(Boolean)
                .join(" · ")}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
