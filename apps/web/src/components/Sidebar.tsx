import {
  BookOpen,
  FileText,
  FolderKanban,
  LayoutGrid,
  Settings,
  Sparkles,
} from "lucide-react";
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

const workspaceItems = [
  { key: "projects", icon: FolderKanban },
  { key: "literature", icon: BookOpen },
  { key: "documents", icon: FileText },
] as const;

const analysisItems = [
  { key: "assistant", icon: Sparkles },
  { key: "matrix", icon: LayoutGrid },
  { key: "settings", icon: Settings },
] as const;

export function Sidebar({ strings, active, onNavigate }: SidebarProps) {
  const renderItem = (key: Section, Icon: typeof FolderKanban) => (
    <li key={key}>
      <button
        type="button"
        className="rk-nav-item"
        aria-current={key === active ? "page" : undefined}
        disabled={key === "settings"}
        onClick={() => onNavigate(key)}
      >
        <Icon className="rk-nav-icon" size={16} strokeWidth={1.5} aria-hidden="true" />
        <span>{strings.nav[key]}</span>
      </button>
    </li>
  );

  return (
    <aside className="rk-sidebar" aria-label={strings.topbar.workspace}>
      <div className="rk-brand">
        <span className="rk-mark" aria-hidden="true">RK</span>
        <div>
          <div className="rk-brand-name">{strings.appName}</div>
          <p className="rk-tagline">{strings.tagline}</p>
        </div>
      </div>

      <nav aria-label={strings.topbar.workspace}>
        <div className="rk-nav-section">
          <div className="rk-nav-label">{strings.navGroup.workspace}</div>
          <ul className="rk-nav-list">
            {workspaceItems.map((item) => renderItem(item.key, item.icon))}
          </ul>
        </div>
        <div className="rk-nav-section">
          <div className="rk-nav-label">{strings.navGroup.analysis}</div>
          <ul className="rk-nav-list">
            {analysisItems.map((item) => renderItem(item.key, item.icon))}
          </ul>
        </div>
      </nav>

      <div className="rk-sidebar-foot">{strings.sidebarFoot}</div>
    </aside>
  );
}
