import type { ShellStrings } from "../i18n/en/shell";

interface SidebarProps {
  strings: ShellStrings;
}

const items = [
  "projects",
  "literature",
  "documents",
  "matrix",
  "settings",
] as const;

export function Sidebar({ strings }: SidebarProps) {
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
          {items.map((key, index) => (
            <li key={key} style={{ marginBottom: 4 }}>
              <button
                type="button"
                aria-current={index === 0 ? "page" : undefined}
                style={{
                  width: "100%",
                  textAlign: "left",
                  padding: "8px 12px",
                  borderRadius: "var(--rk-radius-control)",
                  border: "none",
                  cursor: "pointer",
                  color: index === 0 ? "var(--rk-primary)" : "var(--rk-text)",
                  background:
                    index === 0 ? "var(--rk-surface-muted)" : "transparent",
                  font: "inherit",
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
