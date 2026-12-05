# RisetKit — Architecture

**Status:** Approved implementation baseline  
**Architecture style:** Modular monolith, API-first  
**Version:** MVP 0.1.0

## 1. Architectural principles

1. One backend and one domain/application core serve Web and CLI.
2. Modular monolith first; split services only when justified by measured scale.
3. Provider and research-source integrations sit behind adapters.
4. Evidence is a first-class domain object, not decorative text.
5. Local-first document storage; remote model calls are explicit user-configured actions.
6. Long-running work is represented as jobs with status and bounded retries.
7. API contracts are versioned and documented.
8. No agent may execute arbitrary shell commands or browse arbitrary websites in MVP.

## 2. High-level topology

```text
                 ┌────────────────────────┐
                 │     React Web App      │
                 │  TypeScript + Tailwind │
                 └───────────┬────────────┘
                             │ HTTPS / REST
                 ┌───────────▼────────────┐
                 │      FastAPI API       │
                 │ Auth, validation, DTOs │
                 └───────────┬────────────┘
                             │
                 ┌───────────▼────────────┐
                 │ Application Services   │
                 │ Use cases / workflows  │
                 └───────────┬────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
 ┌────────▼────────┐ ┌───────▼────────┐ ┌───────▼────────┐
 │ Research Domain │ │ Agent Runtime  │ │ Document Core  │
 │ Projects/Papers │ │ Tools/Planner   │ │ PDF/Chunks     │
 └────────┬────────┘ └───────┬────────┘ └───────┬────────┘
          │                  │                  │
 ┌────────▼────────┐ ┌───────▼────────┐ ┌───────▼────────┐
 │ Source Adapters │ │ LLM Adapters   │ │ Local Storage  │
 │ OpenAlex/Crossref││ OpenAI-compatible││ PDF originals │
 └─────────────────┘ └────────────────┘ └────────────────┘

                 ┌────────────────────────┐
                 │ PostgreSQL             │
                 │ metadata, jobs, chunks │
                 └────────────────────────┘

                 ┌────────────────────────┐
                 │ Python CLI             │
                 │ Calls the same API     │
                 └────────────────────────┘
```

## 3. Proposed repository layout

```text
risetkit/
├── apps/
│   ├── api/
│   │   ├── risetkit_api/
│   │   │   ├── routers/
│   │   │   ├── dependencies/
│   │   │   ├── middleware/
│   │   │   └── main.py
│   │   └── tests/
│   └── web/
│       ├── src/
│       │   ├── app/
│       │   ├── components/
│       │   ├── features/
│       │   ├── hooks/
│       │   ├── i18n/
│       │   └── lib/
│       └── public/
├── packages/
│   ├── core/
│   │   └── risetkit_core/
│   │       ├── domain/
│   │       ├── application/
│   │       ├── ports/
│   │       └── config/
│   ├── agent/
│   │   └── risetkit_agent/
│   │       ├── runtime/
│   │       ├── tools/
│   │       ├── prompts/
│   │       ├── schemas/
│   │       └── evaluation/
│   ├── providers/
│   │   └── risetkit_providers/
│   │       ├── base.py
│   │       ├── openai_compatible/
│   │       ├── gemini/
│   │       └── testing/
│   ├── sources/
│   │   └── risetkit_sources/
│   │       ├── base.py
│   │       ├── openalex/
│   │       └── crossref/
│   └── documents/
│       └── risetkit_documents/
│           ├── pdf/
│           ├── extraction/
│           └── storage/
├── cli/
│   └── risetkit_cli/
├── migrations/
├── tests/
│   ├── fixtures/
│   ├── integration/
│   ├── evaluation/
│   └── e2e/
├── docs/
├── scripts/
├── docker/
├── .github/
│   ├── workflows/
│   └── ISSUE_TEMPLATE/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── package.json
├── .env.example
├── AGENTS.md
├── PRD.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── DESIGN_SYSTEM.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── README.md
```

The layout is a logical modular-monolith structure. Do not create a separately deployed service for every package.

## 4. Runtime components

### 4.1 Web application
- React + TypeScript.
- Calls the versioned REST API.
- Does not call LLM providers directly.
- Does not store provider API keys in browser storage.
- Uses server-side pagination and explicit loading/error states.
- Uses English as default locale and Indonesian as a supported locale.

### 4.2 API
- FastAPI routers validate requests and responses.
- Application services coordinate use cases.
- Domain rules must not depend on FastAPI or ORM classes.
- API schemas are separate from database models.
- Generate OpenAPI documentation from FastAPI.
- Prefix endpoints with `/api/v1`.

### 4.3 Application/domain core
Core entities:
- `ResearchProject`
- `Paper`
- `ProjectPaper` (association)
- `Document`
- `DocumentPage` or page-aware text chunks
- `ResearchJob`
- `Evidence`
- `LiteratureMatrix`
- `ProviderConfig` (secret material must be encrypted or stored in environment/config outside DB)

Core value objects:
- `DOI`
- `EvidenceStatus` (`verified`, `partially_verified`, `unverified`)
- `JobStatus` (`queued`, `running`, `succeeded`, `failed`, `cancelled`)
- `SourceAttribution`

### 4.4 Agent runtime
MVP agent is a bounded workflow runner, not an unrestricted autonomous agent.

Responsibilities:
- Accept a typed task request.
- Select an explicitly allowed tool.
- Call a configured model through an adapter.
- Validate structured model output.
- Resolve evidence references against retrieved chunks/pages.
- Return a result with provenance and status.
- Enforce timeouts, token budgets, maximum steps, and retry limits.

MVP allowed tools:
- `search_literature`
- `get_paper_metadata`
- `read_project_document`
- `retrieve_document_passages`
- `extract_literature_fields`
- `validate_doi`
- `build_literature_matrix`

Not allowed in MVP:
- Arbitrary shell execution.
- Arbitrary filesystem access.
- Unrestricted browser automation.
- Sending emails or external messages.
- Autonomous publication/submission.

### 4.5 Provider adapters
Define a stable interface such as:

```python
class LLMProvider(Protocol):
    async def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: type,
        temperature: float = 0.0,
        max_output_tokens: int | None = None,
    ) -> object: ...
```

Implementation notes:
- First supported adapter: OpenAI-compatible endpoint.
- Gemini adapter is a planned P0 adapter if integration tests can be run against a real or official test endpoint.
- Anthropic and Ollama are P1.
- Keep provider-specific request/response mapping inside adapters.
- Never return secret values to clients.
- Normalize provider errors into internal error types.

### 4.6 Research source adapters
Common interface:
- `search(query, filters, pagination) -> SearchPage`
- `get_by_id(source_id) -> PaperMetadata`
- `normalize(raw_record) -> PaperMetadata`

Initial sources:
- OpenAlex.
- Crossref.
- arXiv can be added as an optional source after the two primary adapters are stable.

Record the source name, source record ID, retrieval timestamp, and original URL where available. Metadata from external services is not proof that full text is accessible.

### 4.7 Document processing
Pipeline:
1. Validate upload (size, extension, MIME/signature).
2. Generate internal document ID and safe storage key.
3. Store original PDF outside public web root.
4. Extract page-aware text using PyMuPDF.
5. Normalize whitespace while preserving page boundaries.
6. Create bounded chunks with `document_id`, `page_number`, and offsets.
7. Mark document ready or failed with a safe error message.

Do not silently treat an empty extraction as a successful parse. OCR is a later optional adapter.

## 5. Evidence data contract

Every evidence reference should include:
- `evidence_id`
- `document_id`
- `page_number` (1-based for user display)
- `chunk_id` or stable passage identifier
- `quote` (short, exact excerpt from extracted source)
- `source_hash` or document version reference
- `verification_status`

Every AI answer should return structured claims:

```json
{
  "answer": "A concise answer based on the selected documents.",
  "claims": [
    {
      "text": "The study used a quasi-experimental design.",
      "status": "verified",
      "evidence_ids": ["ev_123"]
    }
  ],
  "limitations": ["The uploaded PDF does not state the sample size."],
  "abstained": false
}
```

The server must validate that each evidence ID exists and belongs to the selected project/document scope. The model cannot invent valid evidence IDs; only server-issued IDs are accepted.

Verification means the cited passage exists and is linked to the claim for user inspection. It does not mean the scientific claim is independently proven true.

## 6. Data model (initial)

- `users` (optional for single-user local MVP; design for future auth)
- `projects`: id, name, description, research_question, locale, timestamps
- `papers`: id, normalized_doi, title, authors_json, year, venue, abstract, source_metadata_json, source, source_id, retrieved_at
- `project_papers`: project_id, paper_id, status, notes, created_at
- `documents`: id, project_id, paper_id nullable, original_filename, storage_key, sha256, mime_type, size_bytes, status, page_count, error_code, timestamps
- `document_pages`: id, document_id, page_number, extracted_text
- `document_chunks`: id, document_id, page_number, chunk_index, text, char_start, char_end
- `research_jobs`: id, project_id, job_type, status, input_json, result_json, error_code, created_at, updated_at
- `evidence`: id, project_id, document_id, chunk_id, page_number, quote, status
- `literature_matrices`: id, project_id, title, content_json, created_at, updated_at

Use UUIDs or another non-guessable identifier. Add foreign keys, indexes, and cascade behavior deliberately. Store large PDF binaries on local disk in MVP, not in PostgreSQL.

## 7. API surface (MVP proposal)

All routes under `/api/v1`.

| Method | Route | Purpose |
|---|---|---|
| GET/POST | `/projects` | List/create projects |
| GET/PATCH/DELETE | `/projects/{id}` | Read/update/delete project |
| GET | `/literature/search` | Search configured sources |
| POST | `/projects/{id}/papers` | Save paper to project |
| GET/DELETE | `/projects/{id}/papers/{paper_id}` | Read/remove project paper |
| POST | `/projects/{id}/documents` | Upload PDF |
| GET | `/documents/{id}` | Document status/details |
| DELETE | `/documents/{id}` | Delete document |
| POST | `/projects/{id}/questions` | Ask evidence-grounded question |
| POST | `/projects/{id}/matrices` | Generate matrix |
| GET/PATCH | `/matrices/{id}` | Read/edit matrix |
| GET | `/jobs/{id}` | Poll job status |
| GET | `/health` | Health check |

Use multipart upload for PDFs. Use pagination for list/search endpoints. Return consistent error envelopes and request IDs.

## 8. CLI architecture

CLI uses Typer and calls `/api/v1`. It must not import database models or invoke internal agent classes directly.

Proposed commands:
- `risetkit config set-server`
- `risetkit project create|list|use`
- `risetkit search`
- `risetkit paper save`
- `risetkit document add`
- `risetkit job status`
- `risetkit ask`
- `risetkit matrix generate|export`

Support human-readable output and `--json` for scripting. Do not echo API tokens.

## 9. Storage, privacy, and security

- Local PDF storage path configurable via `RISETKIT_DATA_DIR`.
- PostgreSQL stores metadata and extracted text.
- External LLM provider calls may transmit selected document passages; disclose this before first use and in provider settings.
- Support a no-external-LLM mode for metadata and document organization; AI features requiring remote models remain disabled until configured.
- For non-localhost deployments, require authentication and secure secret configuration.
- Do not expose raw uploaded files via static file serving.
- Validate path handling; never trust user-supplied storage paths.
- Enforce project scoping on every document, paper, matrix, and job lookup.
- Apply upload limits, request limits, timeouts, and bounded retries.
- Use TLS at the reverse proxy for remote deployments.
- Provide deletion behavior for original files and derived text/chunks.
- Logs must not contain API keys or full document contents by default.

## 10. Background jobs

PDF parsing and matrix generation can be long-running.

MVP recommendation:
- Define a `JobRunner` abstraction.
- Start with a database-backed worker/polling implementation if it meets expected local concurrency.
- If a separate worker process is needed, use the same application package and queue contract.
- Redis/Celery/RQ are not mandatory in the first iteration; add only when reliability/concurrency needs justify them.
- Jobs must be idempotent where possible and expose queued/running/succeeded/failed states.

## 11. Testing strategy

- Unit: domain rules, DOI normalization, deduplication, evidence validation, chunking.
- Contract: provider and source adapters using mocked HTTP responses.
- Integration: PostgreSQL repositories, migrations, upload pipeline, API project isolation.
- Evaluation: curated PDFs and questions with expected evidence pages.
- E2E: create project → search → save paper → upload PDF → ask → matrix → export.
- Security: upload validation, path traversal, secret redaction, cross-project access attempts.

Use deterministic fake LLM providers for CI. Live provider tests should be opt-in and never require a user's real secret in public CI.

## 12. Deployment

Docker Compose MVP services:
- `api`
- `web`
- `db`
- optional `worker` if job runner is separated

Persistent volumes:
- PostgreSQL data.
- RisetKit document data.

Do not publish PostgreSQL to the public internet by default. Provide health checks, restart policies, migrations, and documented backup/restore steps.

## 13. Architecture decision records

Create `docs/adr/` for decisions that materially change architecture. Initial decisions:
- ADR-001: Modular monolith for MVP.
- ADR-002: Web and CLI share REST API.
- ADR-003: Local filesystem for original PDFs.
- ADR-004: Evidence-first structured agent output.
- ADR-005: Provider/source adapters.
- ADR-006: PostgreSQL first; vector search only when justified.
