interface NavStrings {
  projects: string;
  literature: string;
  documents: string;
  matrix: string;
  settings: string;
}

interface TopbarStrings {
  workspace: string;
  language: string;
}

interface HealthStrings {
  checking: string;
  ok: string;
  degraded: string;
  unavailable: string;
}

interface WelcomeStrings {
  title: string;
  body: string;
}

/** Structural type: translations may differ in wording but not in keys. */
export interface ShellStrings {
  appName: string;
  tagline: string;
  nav: NavStrings;
  topbar: TopbarStrings;
  health: HealthStrings;
  welcome: WelcomeStrings;
}

export const en: ShellStrings = {
  appName: "RisetKit",
  tagline: "Research smarter. Verify everything.",
  nav: {
    projects: "Projects",
    literature: "Literature",
    documents: "Documents",
    matrix: "Literature Matrix",
    settings: "Settings",
  },
  topbar: {
    workspace: "Workspace",
    language: "Language",
  },
  health: {
    checking: "Checking API…",
    ok: "API connected",
    degraded: "Database unavailable",
    unavailable: "API unreachable",
  },
  welcome: {
    title: "Your research workspace",
    body: "Create a project to start collecting literature and documents. Research workflows arrive in the next milestones.",
  },
};
