import { useEffect, useState, type FormEvent } from "react";
import { createProject, listProjects, type Project } from "../../lib/api";
import type { ShellStrings } from "../../i18n/en/shell";

interface ProjectsPanelProps {
  strings: ShellStrings;
  onOpen: (project: Project) => void;
}

export function ProjectsPanel({ strings, onOpen }: ProjectsPanelProps) {
  const [projects, setProjects] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    listProjects()
      .then(setProjects)
      .catch((err: unknown) => {
        if (err instanceof Error && err.name !== "AbortError") {
          setError(err.message);
        }
      })
      .finally(() => setLoading(false));
    return () => controller.abort();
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
      setError(err instanceof Error ? err.message : "Failed to create project");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section aria-label={strings.nav.projects}>
      <h2 style={{ marginTop: 0 }}>{strings.nav.projects}</h2>
      <form onSubmit={handleCreate} style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        <label htmlFor="project-name" style={{ position: "absolute", left: -9999 }}>
          {strings.projects.nameLabel}
        </label>
        <input
          id="project-name"
          value={name}
          onChange={(event) => setName(event.target.value)}
          placeholder={strings.projects.namePlaceholder}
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
        <button type="submit" disabled={saving} style={primaryButton}>
          {saving ? strings.projects.creating : strings.projects.create}
        </button>
      </form>

      {error && <p role="alert" style={{ color: "var(--rk-danger)" }}>{error}</p>}
      {loading && <p>{strings.common.loading}</p>}
      {!loading && projects.length === 0 && <p>{strings.projects.empty}</p>}

      <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
        {projects.map((project) => (
          <li key={project.id} style={{ marginBottom: 8 }}>
            <button
              type="button"
              onClick={() => onOpen(project)}
              style={{
                width: "100%",
                textAlign: "left",
                padding: 16,
                background: "var(--rk-surface)",
                border: "1px solid var(--rk-border)",
                borderRadius: "var(--rk-radius-card)",
                color: "var(--rk-text)",
                cursor: "pointer",
                font: "inherit",
              }}
            >
              <strong>{project.name}</strong>
              <span style={{ display: "block", marginTop: 4, color: "var(--rk-text-muted)", fontSize: 12 }}>
                {project.locale.toUpperCase()} · {new Date(project.created_at).toLocaleDateString()}
              </span>
            </button>
          </li>
        ))}
      </ul>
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
