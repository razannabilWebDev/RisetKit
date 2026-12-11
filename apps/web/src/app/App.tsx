import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";
import { HealthBadge } from "../components/HealthBadge";
import { Sidebar, type Section } from "../components/Sidebar";
import { AssistantPanel } from "../features/assistant/AssistantPanel";
import { DocumentsPanel } from "../features/documents/DocumentsPanel";
import { LiteraturePanel } from "../features/literature/LiteraturePanel";
import { MatrixPanel } from "../features/matrix/MatrixPanel";
import { ProjectsPanel } from "../features/projects/ProjectsPanel";
import { translate, type Locale } from "../i18n";
import { listProjectPapers, type Paper, type Project } from "../lib/api";

export function App() {
  const [locale, setLocale] = useState<Locale>("en");
  const [section, setSection] = useState<Section>("projects");
  const [project, setProject] = useState<Project | null>(null);
  const [papers, setPapers] = useState<Paper[]>([]);
  const [dark, setDark] = useState(false);
  const strings = translate(locale);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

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
    <div className="rk-shell">
      <Sidebar strings={strings} active={section} onNavigate={setSection} />
      <div className="rk-main">
        <header className="rk-topbar">
          <span className="rk-breadcrumb">
            {project ? `${strings.topbar.workspace} / ${project.name}` : strings.topbar.workspace}
          </span>
          <div className="rk-topbar-actions">
            <HealthBadge strings={strings} />
            <button
              type="button"
              className="rk-btn rk-btn-icon rk-btn-quiet"
              onClick={() => setDark((current) => !current)}
              aria-label={strings.topbar.theme}
              title={strings.topbar.theme}
            >
              {dark ? (
                <Sun className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
              ) : (
                <Moon className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
              )}
            </button>
            <label className="rk-visually-hidden" htmlFor="locale-select">
              {strings.topbar.language}
            </label>
            <select
              id="locale-select"
              className="rk-input"
              style={{ width: "auto" }}
              value={locale}
              onChange={(event) => setLocale(event.target.value as Locale)}
            >
              <option value="en">English</option>
              <option value="id">Bahasa Indonesia</option>
            </select>
          </div>
        </header>

        <main className="rk-content">
          {section === "projects" && (
            <>
              <h1 className="rk-title">{strings.welcome.title}</h1>
              <p className="rk-subtitle">{strings.welcome.body}</p>
              <ProjectsPanel
                strings={strings}
                locale={locale === "id" ? "id-ID" : "en-GB"}
                onOpen={handleOpen}
              />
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
          {section === "settings" && (
            <p className="rk-subtitle">{strings.common.comingSoon}</p>
          )}
        </main>
      </div>
    </div>
  );
}
