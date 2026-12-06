# RisetKit — Roadmap

**Release target:** MVP v0.1.0  
**Planning assumption:** one primary developer using OpenCode, with limited weekly availability. Six weeks is an optimistic focused build; allow 8–10 weeks if working part-time or if provider/PDF edge cases take longer.

## Product milestones

### Milestone 0 — Project foundation (Week 1) ✅ Implemented
**Goal:** reproducible repository and development environment.

**Status:** accepted — Docker Compose stack, health API, React shell, Alembic
`0001_initial`, CI and tests verified locally (commit `212367e`).

Tasks:
- Initialize monorepo and Python/Node tooling.
- Add formatting, linting, type checking, and test commands.
- Create FastAPI app and React app.
- Add PostgreSQL and Docker Compose.
- Add configuration loading and `.env.example`.
- Add health endpoint and CI workflow.
- Add initial database migration.

Acceptance:
- `docker compose up --build` starts the stack.
- Web can reach API health endpoint.
- CI runs backend and frontend checks.
- No secrets committed.

### Milestone 1 — Projects and literature discovery (Week 2) ✅ Implemented
**Goal:** users can create a project and discover/save papers.

**Status:** implemented — project CRUD, `Paper`/`DOI` core rules, OpenAlex and
Crossref source adapters (contract-tested with mocked HTTP), conservative DOI/title
deduplication, Alembic `0002_papers`, project-scoped API, and Web UI for
search/save. Verified with live OpenAlex search and real PostgreSQL in Docker.

Tasks:
- Project CRUD.
- Common Paper metadata schema.
- OpenAlex adapter.
- Crossref adapter.
- Search pagination and filters.
- DOI normalization and duplicate detection.
- Literature results UI and save-to-project flow.

Acceptance:
- Search results identify their source.
- Missing metadata stays null/unknown.
- User can save and remove a paper.
- DOI duplicate tests pass.

### Milestone 2 — PDF ingestion and evidence foundation (Weeks 3–4) ✅ Implemented
**Goal:** safely import papers and preserve page-level provenance.

**Status:** implemented — PDF upload validation, local storage, page-aware
PyMuPDF extraction, bounded chunking, job/status records, evidence issue +
server-side validation service, Alembic `0003_documents`, project-scoped API and
Documents UI. Verified with synthetic PDFs through the API: `ready` status,
page numbers retained, invalid uploads rejected, cross-project access 404,
evidence quotes must be exact excerpts. Live Docker/Postgres re-run pending because
Docker Desktop was unavailable during final verification.

Tasks:
- PDF upload validation.
- Local file storage service.
- PyMuPDF page extraction.
- Document processing job/status.
- Page-aware chunking.
- Document viewer/basic extracted-text view.
- Evidence entity and validation service.

Acceptance:
- Valid text PDF becomes ready.
- Invalid/non-PDF/oversized upload is rejected.
- Page numbers are retained.
- Failed/empty extraction is not marked ready.
- Project isolation and deletion tests pass.

### Milestone 3 — Model adapters and evidence-grounded Q&A (Week 5) ✅ Implemented
**Goal:** ask questions about selected PDFs with inspectable evidence.

**Status:** implemented — `LLMProvider` port, OpenAI-compatible adapter,
Gemini adapter (contract-tested with mocked HTTP; NOT verified against a live
endpoint because no credentials were available), secret redaction, bounded
agent with allowlisted tools/step budget, structured answer schema, server-side
evidence-ID validation with abstention, `0004_answers` migration, Q&A API and
Assistant UI. Verified with fake provider end-to-end: valid evidence →
`verified` claim; fabricated ID → abstention. Live provider smoke test remains
opt-in per AGENTS.md.

Tasks:
- LLM provider protocol.
- OpenAI-compatible adapter.
- Gemini adapter if official SDK and test access are available.
- Provider configuration and secret redaction.
- Retrieval of passages from selected documents.
- Structured answer schema.
- Evidence ID validation and abstention behavior.
- Q&A UI with evidence panel.

Acceptance:
- Fake provider tests run in CI.
- Live adapter smoke test is opt-in.
- Every cited evidence ID resolves to a valid passage/page.
- Insufficient evidence produces an explicit abstention.
- No provider key appears in browser responses or logs.

### Milestone 4 — Literature matrix (Week 6) ✅ Implemented
**Goal:** transform selected papers into an editable evidence-backed comparison.

**Status:** implemented — six required fields with explicit `Not found in source`,
evidence-linked cells with server-side ID validation, editable cells marked as
user edits, CSV/Markdown export with formula-injection neutralisation,
`0005_matrices` migration, project-scoped API and Matrix UI. Verified end-to-end
with a fake provider: generate → edit → export both formats.

Tasks:
- Matrix schema and extraction prompts.
- Generate matrix for selected papers/documents.
- Evidence links per field.
- Editable cells.
- CSV and Markdown export.

Acceptance:
- Required fields are present, including explicit “not found”.
- Matrix values can be traced to evidence where available.
- User edits persist.
- Export output is valid and tested.

### Milestone 5 — CLI, localization, release hardening (Weeks 7–8)
**Goal:** complete the shared workflow and prepare public v0.1.0.

Tasks:
- Typer CLI using REST API.
- Server/token configuration.
- Project, search, document, ask, job, matrix commands.
- `--json` output.
- English and Indonesian UI strings.
- Security and dependency review.
- End-to-end workflow tests.
- README, CONTRIBUTING, SECURITY, license, screenshots/demo.
- Release notes and tagged release.

Acceptance:
- CLI and Web use the same API behavior.
- Full E2E flow passes.
- Fresh Docker install follows docs.
- Secret scanning and critical security tests pass.
- Public release checklist completed.

## Scope priority

### P0 — Must ship in v0.1.0
- Project management.
- OpenAlex and Crossref search.
- Save paper metadata and DOI deduplication.
- Text-based PDF upload and page extraction.
- One working OpenAI-compatible provider.
- Evidence-grounded PDF Q&A with abstention.
- Literature matrix generation/editing.
- CSV and Markdown export.
- Web UI and basic CLI.
- English + Indonesian UI.
- Docker Compose, tests, docs.

Gemini is a target P0 integration only if it can be implemented and tested without destabilizing the core provider interface. Otherwise ship it as the first P1 adapter.

### P1 — Post-MVP
- Gemini adapter if not shipped in P0.
- Anthropic and Ollama adapters.
- BibTeX and DOCX export.
- Zotero integration.
- OCR for scanned PDFs.
- Semantic retrieval/pgvector and reranking, if evaluation shows lexical retrieval is insufficient.
- Custom matrix templates.
- More source adapters such as arXiv and Semantic Scholar, subject to API terms.

### P2 — Longer-term
- Systematic review workflow with human screening.
- Team workspaces and collaboration.
- Research trend monitoring.
- Plugin/extension marketplace.
- Advanced agent orchestration.
- Hosted SaaS offering.
- Institutional integrations.

## Release gates

### Alpha
- App boots locally.
- Projects and literature search work.
- PDF pipeline works on fixtures.

### Beta
- Q&A evidence validation works.
- Matrix generation works.
- Critical project/document isolation tests pass.
- Known limitations are documented.

### v0.1.0
- Web and CLI core workflows.
- English and Indonesian.
- Docker installation.
- Security review.
- Documentation and contribution guide.
- No unresolved critical/high severity security issue.

## Evaluation and quality gates

Maintain a small versioned evaluation set:
- At least 10 legally usable sample PDFs or synthetic fixtures.
- At least 30 questions covering direct lookup, cross-page synthesis, missing evidence, and misleading questions.
- Expected page references and acceptable answer criteria.
- Track evidence precision, evidence coverage, abstention correctness, and extraction completeness.
- Do not claim a target score unless the evaluation has actually been run and results are published.

## Weekly development routine

1. Pick one milestone slice.
2. Ask OpenCode to inspect relevant files before editing.
3. Implement one vertical slice (API + UI + tests).
4. Run formatter, linter, type checker, unit and integration tests.
5. Manually verify the user journey.
6. Update docs and roadmap status.
7. Commit a coherent change.

## Deferred until there is evidence of need

Do not add microservices, Kubernetes, Redis, Celery, vector database, multi-agent collaboration, or a plugin marketplace just because they are popular. Add complexity only when a measured product requirement justifies it.
