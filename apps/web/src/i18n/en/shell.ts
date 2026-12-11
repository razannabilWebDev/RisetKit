interface NavStrings {
  projects: string;
  literature: string;
  documents: string;
  assistant: string;
  matrix: string;
  settings: string;
}

interface TopbarStrings {
  workspace: string;
  language: string;
  theme: string;
}

interface NavGroupStrings {
  workspace: string;
  analysis: string;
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

interface CommonStrings {
  loading: string;
  error: string;
  comingSoon: string;
}

interface MatrixStrings {
  title: string;
  generate: string;
  generating: string;
  nameLabel: string;
  namePlaceholder: string;
  selectSource: string;
  noSources: string;
  empty: string;
  source: string;
  edited: string;
  evidence: string;
  exportCsv: string;
  exportMd: string;
  edit: string;
  save: string;
}

interface AssistantStrings {
  title: string;
  questionLabel: string;
  questionPlaceholder: string;
  ask: string;
  asking: string;
  notConfigured: string;
  answer: string;
  evidence: string;
  verified: string;
  partiallyVerified: string;
  unverified: string;
  limitations: string;
  abstained: string;
  model: string;
  empty: string;
}

interface DocumentStrings {
  title: string;
  uploadLabel: string;
  upload: string;
  uploading: string;
  empty: string;
  ready: string;
  failed: string;
  processing: string;
  queued: string;
  pages: string;
  chunks: string;
  viewText: string;
  hideText: string;
  delete: string;
  selectProjectFirst: string;
  uploaded: string;
  noText: string;
}

interface ProjectStrings {
  nameLabel: string;
  namePlaceholder: string;
  create: string;
  creating: string;
  empty: string;
}

interface LiteratureStrings {
  searchLabel: string;
  searchPlaceholder: string;
  search: string;
  searching: string;
  noResults: string;
  save: string;
  saved: string;
  duplicateSaved: string;
  completeness: string;
  activeProject: string;
  selectProjectFirst: string;
  savedPapers: string;
  noSavedPapers: string;
}

/** Structural type: translations may differ in wording but not in keys. */
export interface ShellStrings {
  appName: string;
  tagline: string;
  nav: NavStrings;
  topbar: TopbarStrings;
  navGroup: NavGroupStrings;
  sidebarFoot: string;
  health: HealthStrings;
  welcome: WelcomeStrings;
  common: CommonStrings;
  assistant: AssistantStrings;
  matrix: MatrixStrings;
  documents: DocumentStrings;
  projects: ProjectStrings;
  literature: LiteratureStrings;
}

export const en: ShellStrings = {
  appName: "RisetKit",
  tagline: "Research smarter. Verify everything.",
  nav: {
    projects: "Projects",
    literature: "Literature",
    documents: "Documents",
    assistant: "Assistant",
    matrix: "Literature Matrix",
    settings: "Settings",
  },
  topbar: {
    workspace: "Workspace",
    language: "Language",
    theme: "Theme",
  },
  navGroup: {
    workspace: "Workspace",
    analysis: "Analysis",
  },
  sidebarFoot: "Local workspace · v0.1.0",
  health: {
    checking: "Checking API…",
    ok: "API connected",
    degraded: "Database unavailable",
    unavailable: "API unreachable",
  },
  welcome: {
    title: "Research projects",
    body: "Keep literature, imported PDFs, evidence and comparison tables in one local workspace.",
  },
  common: {
    loading: "Loading…",
    error: "Something went wrong",
    comingSoon: "This section is not available yet.",
  },
  matrix: {
    title: "Literature Matrix",
    generate: "Generate matrix",
    generating: "Generating…",
    nameLabel: "Matrix name",
    namePlaceholder: "e.g. Method comparison",
    selectSource: "Select document sources",
    noSources: "Upload a PDF and issue evidence first.",
    empty: "No matrix yet. Generate one from your documents.",
    source: "Source",
    edited: "edited",
    evidence: "evidence",
    exportCsv: "Export CSV",
    exportMd: "Export Markdown",
    edit: "Edit",
    save: "Save",
  },
  assistant: {
    title: "Ask your documents",
    questionLabel: "Question",
    questionPlaceholder: "e.g. What method did the study use?",
    ask: "Ask",
    asking: "Asking…",
    notConfigured:
      "AI is disabled. Set LLM_API_KEY and LLM_MODEL on the server to enable evidence-grounded answers.",
    answer: "Answer",
    evidence: "Evidence",
    verified: "Verified",
    partiallyVerified: "Partially verified",
    unverified: "Unverified",
    limitations: "Limitations",
    abstained: "Insufficient evidence — no answer was generated.",
    model: "Model",
    empty: "Ask a question to see an answer with linked evidence.",
  },
  documents: {
    title: "Documents",
    uploadLabel: "Choose a PDF",
    upload: "Upload PDF",
    uploading: "Uploading…",
    empty: "No documents yet. Upload a text-based PDF to get started.",
    ready: "Ready",
    failed: "Failed",
    processing: "Processing",
    queued: "Queued",
    pages: "pages",
    chunks: "chunks",
    viewText: "View extracted text",
    hideText: "Hide extracted text",
    delete: "Delete document",
    selectProjectFirst: "Open or create a project before uploading documents.",
    uploaded: "PDF uploaded and processed.",
    noText: "No extracted text available.",
  },
  projects: {
    nameLabel: "Project name",
    namePlaceholder: "e.g. Literature Review 2026",
    create: "New project",
    creating: "Creating…",
    empty: "No projects yet. Create one to get started.",
  },
  literature: {
    searchLabel: "Search literature",
    searchPlaceholder: "Enter keywords, e.g. evidence-based learning",
    search: "Search",
    searching: "Searching…",
    noResults: "No results found. Try different keywords.",
    save: "Save to project",
    saved: "Paper saved to project.",
    duplicateSaved: "Likely duplicate — kept the existing paper.",
    completeness: "Metadata completeness",
    activeProject: "Active project:",
    selectProjectFirst: "Open or create a project before saving papers.",
    savedPapers: "Saved papers",
    noSavedPapers: "No papers saved in this project yet.",
  },
};
