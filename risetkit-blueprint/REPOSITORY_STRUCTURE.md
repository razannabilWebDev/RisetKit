# RisetKit — MVP Repository Structure

This is the proposed monorepo layout for the MVP. Keep the initial implementation small: create folders when the corresponding feature is implemented rather than generating empty abstractions everywhere.

```text
risetkit/
├── apps/
│   ├── api/
│   │   ├── risetkit_api/
│   │   │   ├── routers/
│   │   │   │   ├── health.py
│   │   │   │   ├── projects.py
│   │   │   │   ├── literature.py
│   │   │   │   ├── documents.py
│   │   │   │   ├── questions.py
│   │   │   │   ├── matrices.py
│   │   │   │   └── jobs.py
│   │   │   ├── dependencies/
│   │   │   ├── middleware/
│   │   │   └── main.py
│   │   └── tests/
│   └── web/
│       ├── src/
│       │   ├── app/
│       │   ├── components/
│       │   ├── features/
│       │   │   ├── projects/
│       │   │   ├── literature/
│       │   │   ├── documents/
│       │   │   ├── assistant/
│       │   │   └── matrix/
│       │   ├── hooks/
│       │   ├── i18n/
│       │   │   ├── en/
│       │   │   └── id/
│       │   └── lib/
│       └── public/
├── packages/
│   ├── core/
│   │   └── risetkit_core/
│   │       ├── domain/
│   │       ├── application/
│   │       ├── ports/
│   │       ├── repositories/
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
│       ├── commands/
│       ├── config.py
│       └── main.py
├── migrations/
├── tests/
│   ├── fixtures/
│   ├── integration/
│   ├── evaluation/
│   └── e2e/
├── docs/
│   ├── adr/
│   ├── api/
│   └── development/
├── docker/
├── scripts/
├── .github/
│   ├── workflows/
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── package.json
├── README.md
├── PRD.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── AGENTS.md
├── DESIGN_SYSTEM.md
├── REPOSITORY_STRUCTURE.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── LICENSE
```

## Module ownership

| Module | Owns | Must not own |
|---|---|---|
| `core` | Domain entities, use cases, ports, shared configuration | HTTP framework details, React |
| `agent` | Bounded workflows, tools, prompts, output validation | Database access without application ports |
| `providers` | LLM provider adapters and normalized errors | Research domain rules |
| `sources` | Literature source adapters and metadata normalization | UI and project permissions |
| `documents` | PDF validation, extraction, chunking, storage interface | Arbitrary filesystem access |
| `apps/api` | HTTP routing, auth, request/response mapping | Core business logic |
| `apps/web` | User experience and API client | Provider credentials or direct LLM calls |
| `cli` | Terminal UX and API client | Direct database or agent runtime access |

## Initial implementation order

1. Repository tooling and health endpoint.
2. Project domain, migration, repository, and API.
3. OpenAlex/Crossref source adapters and literature UI.
4. PDF storage and page-aware extraction.
5. Provider adapter and evidence-grounded Q&A.
6. Literature matrix.
7. CLI.
8. Localization and release hardening.

Do not create all files and classes in advance without a concrete use case. Keep abstractions proportional to the MVP.
