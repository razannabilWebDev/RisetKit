import type { ShellStrings } from "../i18n/en/shell";

export type Section =
  | "projects"
  | "literature"
  | "documents"
  | "assistant"
  | "matrix"
  | "settings";

interface SidebarProps {
  strings: ShellStrings;
  active: Section;
  onNavigate: (section: Section) => void;
}

const items: Section[] = [
  "projects",
  "literature",
  "documents",
  "assistant",
  "matrix",
  "settings",
];

export function Sidebar({ strings, active, onNavigate }: SidebarProps) {
  return (
    <aside
      aria-label={strings.topbar.workspace}
      style={{
        width: "var(--rk-sidebar-width)",
        flexShrink: 0,
        background: "var(--rk-surface)",
        borderRight: "1px solid var(--rk-border)",
        display: "flex",
        flexDirection: "column",
        padding: "20px 12px",
      }}
    >
      <div style={{ padding: "0 12px 20px" }}>
        <strong style={{ fontSize: 16 }}>{strings.appName}</strong>
        <p style={{ margin: "4px 0 0", color: "var(--rk-text-muted)", fontSize: 12 }}>
          {strings.tagline}
        </p>
      </div>
      <nav aria-label={strings.topbar.workspace}>
        <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
          {items.map((key) => (
            <li key={key} style={{ marginBottom: 4 }}>
              <button
                type="button"
                aria-current={key === active ? "page" : undefined}
                onClick={() => onNavigate(key)}
                disabled={key === "matrix" || key === "settings"}
                style={{
                  width: "100%",
                  textAlign: "left",
                  padding: "8px 12px",
                  borderRadius: "var(--rk-radius-control)",
                  border: "none",
                  cursor: key === "matrix" || key === "settings" ? "not-allowed" : "pointer",
                  color: key === active ? "var(--rk-primary)" : "var(--rk-text)",
                  background:
                    key === active ? "var(--rk-surface-muted)" : "transparent",
                  font: "inherit",
                  opacity: key === "matrix" || key === "settings" ? 0.5 : 1,
                }}
              >
                {strings.nav[key]}
              </button>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
}
