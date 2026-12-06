import { useState } from "react";
import { HealthBadge } from "../components/HealthBadge";
import { Sidebar, type Section } from "../components/Sidebar";
import { AssistantPanel } from "../features/assistant/AssistantPanel";
import { DocumentsPanel } from "../features/documents/DocumentsPanel";
import { MatrixPanel } from "../features/matrix/MatrixPanel";
import { LiteraturePanel } from "../features/literature/LiteraturePanel";
import { ProjectsPanel } from "../features/projects/ProjectsPanel";
import { translate, type Locale } from "../i18n";
import { listProjectPapers, type Paper, type Project } from "../lib/api";

export function App() {
  const [locale, setLocale] = useState<Locale>("en");
  const [section, setSection] = useState<Section>("projects");
  const [project, setProject] = useState<Project | null>(null);
  const [papers, setPapers] = useState<Paper[]>([]);
  const strings = translate(locale);

  async function handleOpen(selected: Project) {
    setProject(selected);
    try {
      setPapers(await listProjectPapers(selected.id));
    } catch {
      setPapers([]);
    }
    setSection("literature");
  }

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <Sidebar strings={strings} active={section} onNavigate={setSection} />
      <div style={{ flex: 1, minWidth: 0 }}>
        <header
          style={{
            height: "var(--rk-topbar-height)",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "0 24px",
            background: "var(--rk-surface)",
            borderBottom: "1px solid var(--rk-border)",
          }}
        >
          <span style={{ fontWeight: 600 }}>
            {project ? project.name : strings.topbar.workspace}
          </span>
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <HealthBadge strings={strings} />
            <label htmlFor="locale-select" style={{ fontSize: 12 }}>
              {strings.topbar.language}
            </label>
            <select
              id="locale-select"
              value={locale}
              onChange={(event) => setLocale(event.target.value as Locale)}
              style={{
                padding: "6px 8px",
                borderRadius: "var(--rk-radius-control)",
                border: "1px solid var(--rk-border)",
                background: "var(--rk-surface)",
                color: "var(--rk-text)",
                font: "inherit",
              }}
            >
              <option value="en">English</option>
              <option value="id">Bahasa Indonesia</option>
            </select>
          </div>
        </header>
        <main style={{ padding: "32px", maxWidth: 1100 }}>
          {section === "projects" && (
            <>
              <h1 style={{ fontSize: 26, fontWeight: 600, margin: "0 0 20px" }}>
                {strings.welcome.title}
              </h1>
              <p style={{ color: "var(--rk-text-muted)", marginTop: 0 }}>
                {strings.welcome.body}
              </p>
              <ProjectsPanel strings={strings} onOpen={handleOpen} />
            </>
          )}
          {section === "literature" && (
            <LiteraturePanel
              strings={strings}
              project={project}
              papers={papers}
              onPapersChange={setPapers}
            />
          )}
          {section === "documents" && (
            <DocumentsPanel strings={strings} project={project} />
          )}
          {section === "assistant" && (
            <AssistantPanel strings={strings} project={project} />
          )}
          {section === "matrix" && (
            <MatrixPanel strings={strings} project={project} />
          )}
          {section !== "projects" &&
            section !== "literature" &&
            section !== "documents" &&
            section !== "assistant" &&
            section !== "matrix" && (
            <p style={{ color: "var(--rk-text-muted)" }}>
              {strings.common.comingSoon}
            </p>
          )}
        </main>
      </div>
    </div>
  );
}
