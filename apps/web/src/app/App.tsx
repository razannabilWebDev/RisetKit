import { useState } from "react";
import { HealthBadge } from "../components/HealthBadge";
import { Sidebar } from "../components/Sidebar";
import { translate, type Locale } from "../i18n";

export function App() {
  const [locale, setLocale] = useState<Locale>("en");
  const strings = translate(locale);

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <Sidebar strings={strings} />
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
          <span style={{ fontWeight: 600 }}>{strings.topbar.workspace}</span>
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
          <h1 style={{ fontSize: 26, fontWeight: 600, margin: "0 0 12px" }}>
            {strings.welcome.title}
          </h1>
          <p style={{ color: "var(--rk-text-muted)", margin: 0 }}>
            {strings.welcome.body}
          </p>
        </main>
      </div>
    </div>
  );
}
