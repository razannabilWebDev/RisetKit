import { useEffect, useState, type FormEvent } from "react";
import { ArrowRight, FolderPlus } from "lucide-react";
import { createProject, listProjects, type Project } from "../../lib/api";
import type { ShellStrings } from "../../i18n/en/shell";

interface ProjectsPanelProps {
  strings: ShellStrings;
  locale: string;
  onOpen: (project: Project) => void;
}

export function ProjectsPanel({ strings, locale, onOpen }: ProjectsPanelProps) {
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let active = true;
    listProjects()
      .then((items) => {
        if (active) setProjects(items);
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
  }, []);

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    setError(null);
    try {
      const project = await createProject({ name: name.trim() });
      setProjects((current) => [project, ...current]);
      setName("");
      onOpen(project);
    } catch (err) {
      setError(err instanceof Error ? err.message : strings.common.error);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section aria-label={strings.nav.projects}>
      <h2 className="rk-section-title">{strings.nav.projects}</h2>
      <form className="rk-form-row" onSubmit={handleCreate}>
        <label className="rk-visually-hidden" htmlFor="project-name">
          {strings.projects.nameLabel}
        </label>
        <input
          id="project-name"
          className="rk-input"
          value={name}
          onChange={(event) => setName(event.target.value)}
          placeholder={strings.projects.namePlaceholder}
        />
        <button className="rk-btn rk-btn-primary" type="submit" disabled={saving}>
          <FolderPlus className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
          {saving ? strings.projects.creating : strings.projects.create}
        </button>
      </form>

      {error && <p className="rk-alert rk-alert-error" role="alert">{error}</p>}
      {loading && (
        <div style={{ maxWidth: 320 }}>
          <div className="rk-skeleton" style={{ marginBottom: 8 }} />
          <div className="rk-skeleton" style={{ width: "60%" }} />
        </div>
      )}
      {!loading && projects.length === 0 && (
        <p className="rk-empty">{strings.projects.empty}</p>
      )}

      <ul className="rk-list">
        {projects.map((project) => (
          <li key={project.id}>
            <button
              type="button"
              className="rk-list-row rk-row-clickable"
              onClick={() => onOpen(project)}
            >
              <span className="rk-row-title">{project.name}</span>
              <span className="rk-row-meta rk-mono">
                {project.locale.toUpperCase()} ·{" "}
                {new Date(project.created_at).toLocaleDateString(locale, {
                  year: "numeric",
                  month: "short",
                  day: "numeric",
                })}
              </span>
              <ArrowRight
                className="rk-nav-icon" size={16}
                strokeWidth={1.5}
                aria-hidden="true"
                style={{ float: "right", marginTop: -16, color: "var(--rk-primary)" }}
              />
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
