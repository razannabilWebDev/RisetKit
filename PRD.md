# RisetKit — Product Requirements Document

**Status:** Approved blueprint  
**Version:** 0.1.0 (MVP target)  
**Product type:** Open-source, local-first AI Research Workspace  
**Primary languages:** English and Indonesian  
**License plan:** MIT, subject to dependency/license review

## 1. Product summary

RisetKit helps students and researchers discover academic literature, organize research papers, ask evidence-grounded questions about PDFs, compare studies, and export research artifacts.

RisetKit is not an autonomous academic author. It is a research assistant. Users remain responsible for research decisions, interpretation, originality, and final writing.

**Product principle:** AI should assist research, not invent research.

Every material AI-generated research claim should be traceable to an imported document or a retrieved bibliographic record. The product must distinguish verified, partially verified, and unverified information.

## 2. Problem statement

Students and researchers commonly work across disconnected tools: search portals, PDF readers, spreadsheets, reference managers, writing applications, and AI chat interfaces. This creates friction:
- Research metadata and PDFs become scattered.
- Comparing methods and findings across papers is manual.
- Generic AI chat can produce unsupported claims or fabricated citations.
- Users cannot easily reproduce how an AI-generated summary was produced.
- Cloud-only tools can create privacy, cost, and data-control concerns.

RisetKit brings a focused research workflow into one self-hostable workspace.

## 3. Vision and positioning

**Vision:** an extensible, open-source research workspace where people can inspect, verify, and reuse AI-assisted research workflows.

**Positioning:** evidence-first research workflow software with Web + CLI access, bring-your-own-model support, and local-first document storage.

RisetKit differentiates through:
1. Evidence traceability down to document and page.
2. A persistent project workspace for papers, notes, and analysis.
3. Provider-neutral model integration.
4. Shared Web and CLI workflows.
5. A contributor-friendly extension architecture.

## 4. Target users

### Primary: undergraduate students
Needs: find relevant literature, understand papers, compare previous studies, and prepare literature review materials.

### Secondary: postgraduate students and researchers
Needs: manage larger paper collections, extract structured evidence, and maintain reproducible research notes.

### Tertiary: lecturers and research groups
Needs: organize project literature and share repeatable workflows. Multi-user collaboration is not an MVP requirement.

## 5. Goals and non-goals

### MVP goals
- Create and manage research projects.
- Search bibliographic metadata through supported public APIs.
- Save paper metadata to a project and detect likely duplicates.
- Upload and parse text-based PDF papers.
- Ask questions about imported papers with page-level evidence references.
- Extract a consistent literature matrix from selected papers.
- Configure an external LLM provider using the user's own credentials.
- Use core workflows from both the Web UI and CLI.
- Run locally or self-host with Docker Compose.
- Provide English UI by default and Indonesian translation.

### Explicit non-goals for MVP
- Writing or submitting a complete thesis autonomously.
- Guaranteeing the quality or peer-review status of a publication.
- Paywalled full-text retrieval or bypassing publisher access controls.
- Unrestricted web browsing or general-purpose computer use.
- Automatic systematic-review decisions without human approval.
- Multi-tenant hosted SaaS, billing, teams, or real-time collaboration.
- Mobile native apps.
- Mandatory local LLM hosting.
- OCR for scanned PDFs as a release blocker.
- Zotero/Mendeley synchronization in the first MVP.
- Vector database dependency before retrieval quality requires it.

## 6. Core user journeys

### Journey A — Start a research project
1. User opens RisetKit.
2. User creates a project with title, topic, description, and optional research question.
3. Project workspace opens with Literature, Documents, Matrix, and Activity sections.
4. User can edit project metadata or delete the project with confirmation.

### Journey B — Discover and save literature
1. User enters keywords.
2. RisetKit queries configured sources (initially OpenAlex and Crossref; arXiv may be enabled as an additional source).
3. Results display available title, authors, year, venue, DOI, source, and abstract.
4. User filters and saves selected records to a project.
5. RisetKit flags likely duplicates using normalized DOI first, then conservative title matching.
6. Missing metadata remains missing; the system must not fabricate it.

### Journey C — Import and understand a PDF
1. User uploads a PDF to a project.
2. Backend validates file type, size, and parseability.
3. PDF text is extracted with page boundaries retained.
4. Document status is shown: queued, processing, ready, or failed.
5. User asks a question scoped to one or more selected documents.
6. Answer claims link to source document and page number; snippets are shown for inspection.
7. If evidence is insufficient, the agent says so instead of guessing.

### Journey D — Build a literature matrix
1. User selects saved papers/documents.
2. User runs a matrix extraction job.
3. RisetKit extracts fields: research objective, method, population/sample, data/source, key findings, limitations, and evidence references.
4. Each cell carries evidence status and source references where possible.
5. User reviews and edits the matrix.
6. User exports CSV or Markdown in MVP; DOCX can follow if time permits.

### Journey E — Use CLI
1. User configures the RisetKit server URL and credentials.
2. User creates or selects a project.
3. User searches, imports, analyzes, builds a matrix, and exports using CLI commands.
4. CLI calls the same API and domain workflows as the Web UI; it must not contain a second agent implementation.

## 7. Functional requirements

Priority definitions: **P0** required for MVP; **P1** desirable after core MVP; **P2** future.

### Projects
- FR-PROJ-01 (P0): create, list, view, update, and delete research projects.
- FR-PROJ-02 (P0): project has name, description, research question/topic, language preference, created/updated timestamps.
- FR-PROJ-03 (P0): project data is isolated by project ID.

### Literature discovery
- FR-LIT-01 (P0): search OpenAlex.
- FR-LIT-02 (P0): search Crossref.
- FR-LIT-03 (P1): optional arXiv search.
- FR-LIT-04 (P0): normalize available metadata into a common Paper model.
- FR-LIT-05 (P0): show source provenance and metadata completeness.
- FR-LIT-06 (P0): save and remove papers from a project.
- FR-LIT-07 (P0): prevent duplicate records using DOI and conservative title matching.
- FR-LIT-08 (P1): export bibliography as BibTeX.

### Documents and PDF processing
- FR-DOC-01 (P0): upload PDF to a project.
- FR-DOC-02 (P0): validate MIME/signature, file size, and filename.
- FR-DOC-03 (P0): extract text while preserving page numbers.
- FR-DOC-04 (P0): show processing status and parse errors.
- FR-DOC-05 (P0): store files under a configurable local data directory, outside the web root.
- FR-DOC-06 (P1): OCR scanned documents through an optional adapter.
- FR-DOC-07 (P0): allow users to remove a document and its derived chunks.

### Evidence-grounded Q&A
- FR-QA-01 (P0): answer questions only from selected project documents for document-grounded mode.
- FR-QA-02 (P0): return structured answer claims and evidence references.
- FR-QA-03 (P0): evidence reference includes document ID, page number, and a short source excerpt.
- FR-QA-04 (P0): distinguish verified, partially verified, and unverified output.
- FR-QA-05 (P0): say when the documents do not contain sufficient evidence.
- FR-QA-06 (P0): never invent a DOI, title, author, page number, or quotation.
- FR-QA-07 (P0): show model/provider used and allow user to inspect the prompt/result metadata where safe.
- FR-QA-08 (P1): multi-document semantic retrieval and reranking improvements.

### Literature matrix
- FR-MAT-01 (P0): generate matrix for selected papers/documents.
- FR-MAT-02 (P0): standard fields: objective, method, sample/population, data, findings, limitations.
- FR-MAT-03 (P0): each extracted value can link to its evidence when available.
- FR-MAT-04 (P0): user can edit extracted values.
- FR-MAT-05 (P0): export matrix as CSV and Markdown.
- FR-MAT-06 (P1): DOCX export and customizable matrix templates.

### Model providers
- FR-LLM-01 (P0): provider adapter interface.
- FR-LLM-02 (P0): support at least one OpenAI-compatible endpoint.
- FR-LLM-03 (P0): support Google Gemini through a maintained SDK/adapter if feasible within schedule.
- FR-LLM-04 (P1): support Anthropic and Ollama adapters.
- FR-LLM-05 (P0): credentials supplied by user and stored server-side only.
- FR-LLM-06 (P0): redact secrets from logs and API responses.
- FR-LLM-07 (P0): configurable model name, endpoint, timeout, and token budget.
- FR-LLM-08 (P0): clear error messages for invalid credentials, rate limits, and provider outages.
- FR-LLM-09 (P0): application must not advertise any provider/model as free or unlimited; pricing and quotas are provider-controlled.

### CLI
- FR-CLI-01 (P0): CLI can configure server URL and authentication.
- FR-CLI-02 (P0): CLI supports project list/create/select.
- FR-CLI-03 (P0): CLI supports literature search and save.
- FR-CLI-04 (P0): CLI supports PDF upload and analysis job status.
- FR-CLI-05 (P0): CLI supports matrix generation and export.
- FR-CLI-06 (P0): CLI uses public API contracts, not private database access.

### Localization
- FR-I18N-01 (P0): English is the default UI language.
- FR-I18N-02 (P0): Indonesian translation covers all MVP UI strings.
- FR-I18N-03 (P0): user can switch language without changing research content.
- FR-I18N-04 (P1): CLI supports localized help output where practical; machine-readable output remains language-neutral.

## 8. Non-functional requirements

- NFR-SEC-01: secrets are never exposed to browser clients, logs, error traces, or exported artifacts.
- NFR-SEC-02: uploaded files are validated and stored outside public/static directories.
- NFR-SEC-03: API endpoints enforce project/document ownership boundaries, even in single-user MVP.
- NFR-SEC-04: destructive operations require explicit confirmation in UI/CLI.
- NFR-PRIV-01: document content stays on the self-hosted instance unless the user explicitly invokes an external AI provider.
- NFR-PRIV-02: explain that selected document text may be sent to the configured external model when using remote providers.
- NFR-REL-01: external source/provider calls use timeouts and bounded retries.
- NFR-REL-02: long-running PDF and AI jobs are asynchronous and report status.
- NFR-OBS-01: structured logs include request/job IDs but exclude secrets and full sensitive document text.
- NFR-MAINT-01: type hints, linting, formatting, migrations, and automated tests are required.
- NFR-PORT-01: Docker Compose supports a clean local installation using documented environment variables.
- NFR-A11Y-01: keyboard navigation, visible focus, semantic labels, and adequate contrast for core workflows.
- NFR-PERF-01: pagination for literature search and project lists; do not load entire libraries at once.

## 9. UX and design requirements

- Modern, calm SaaS interface inspired by Linear and Notion; do not copy their branding or exact UI.
- Persistent left navigation: workspace/project navigation.
- Main content area prioritizes reading and structured work.
- Right-side contextual panel may show AI assistant/evidence when space permits.
- Clear empty, loading, success, partial, and error states.
- Evidence references are visually distinct and clickable.
- Use progressive disclosure for advanced provider configuration.
- Responsive layout: desktop-first, usable on tablet; mobile is not a primary MVP target.
- English default, Indonesian switch in settings.

## 10. MVP acceptance criteria

MVP is accepted when all are true:
1. A new user can run the app using the documented Docker Compose flow.
2. User can create a project and search OpenAlex/Crossref.
3. User can save paper metadata and avoid common DOI duplicates.
4. User can upload a valid text-based PDF and see processing status.
5. User can ask a question scoped to an imported PDF and receive page-linked evidence or an explicit insufficient-evidence response.
6. User can generate, edit, and export a literature matrix as CSV/Markdown.
7. At least one OpenAI-compatible provider works using a user-supplied key; Gemini support is included if verified in the implementation environment.
8. Core workflows are accessible from Web and CLI.
9. English and Indonesian MVP UI strings are available.
10. Automated unit/integration tests cover critical domain and security boundaries.
11. `.env.example`, setup docs, license, security policy, and contribution guide are present.

## 11. Success metrics

Initial project metrics (targets, not guarantees):
- Time from clone to first local startup: under 15 minutes on a supported machine.
- At least 80% pass rate on a curated evidence-grounded Q&A evaluation set before public v0.1.0; failures must be documented.
- 100% of displayed evidence links resolve to an existing document and valid page index.
- Zero secrets in automated secret-scanning checks.
- Critical project/document isolation tests pass.
- A new contributor can run tests using documented commands.

Community metrics after release:
- GitHub stars/forks, external contributors, issues resolved, release downloads, and repeat usage. Stars are not a substitute for product quality.

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Hallucinated citations | Evidence schema, DOI lookup, page references, abstention |
| Poor PDF extraction | Parser status, fixtures, extraction quality checks, OCR later |
| Provider API changes | Adapter boundary and contract tests |
| API rate limits | Caching, timeouts, backoff, provider attribution |
| Sensitive documents sent to remote models | Explicit disclosure and local-only processing option where possible |
| Scope creep | P0/P1/P2 scope and release acceptance criteria |
| Model output variability | Structured output validation and evaluation dataset |
| Copyright/licensing concerns | Metadata-first search; user supplies full text; respect source terms |

## 13. Open decisions for implementation

These are implementation details, not blockers to starting:
- Exact PDF upload size default; propose 50 MB configurable.
- Whether authentication is enabled by default for localhost and required for non-localhost deployments.
- Exact provider SDK versions.
- Whether async jobs use a lightweight database-backed queue initially or Redis-backed worker.
- Final brand assets and domain.
