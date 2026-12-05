# RisetKit

**Research smarter. Verify everything.**

RisetKit is an open-source, local-first AI Research Workspace for students and academics. The long-term goal is to help discover literature, organize papers, ask evidence-grounded questions about PDFs, compare studies, and export research artifacts.

> AI should assist research, not invent research.

## Development status

**Foundation milestone (Milestone 0) is being implemented.** The app currently
provides a FastAPI health API, a minimal React shell, PostgreSQL with an
initial migration, Docker Compose, and automated checks. Literature search,
PDF processing and AI workflows are deliberately **not implemented yet** — see
[ROADMAP.md](ROADMAP.md).

## Quickstart (Docker Compose)

```bash
cp .env.example .env
# Set a strong POSTGRES_PASSWORD and RISETKIT_SECRET_KEY in .env
docker compose up --build
```

- Web: <http://localhost:3000>
- API health: <http://localhost:8000/api/v1/health>
- Liveness probe: <http://localhost:8000/health>

The API container waits for PostgreSQL, applies Alembic migrations, then starts
Uvicorn. On a fresh checkout, run `docker compose down -v` to reset volumes.

### Running alongside other Docker projects

Docker resources are global per daemon, so two Compose stacks can collide if
they share a project name, host port, or volume name. RisetKit avoids this by:

- Pinning `COMPOSE_PROJECT_NAME=risetkit` (see `.env.example`). Containers,
  volumes, and networks are namespaced as `risetkit_*` regardless of the
  folder name.
- **Not** publishing PostgreSQL (5432) to the host — it stays on the private
  Compose network.
- Making host ports configurable via `RISETKIT_API_PORT` and
  `RISETKIT_WEB_PORT`.

If another stack already uses port 8000 or 3000, change them in `.env`:

```env
RISETKIT_API_PORT=8100
RISETKIT_WEB_PORT=3100
```

Useful diagnostics when a deploy fails with "port is already allocated" or a
container is unexpectedly restarted:

```bash
docker compose ps
docker compose ls
docker ps --format "table {{.Names}}\t{{.Ports}}\t{{.Status}}"
docker volume ls
```

`docker compose down` only affects the `risetkit` stack; other projects on the
same VPS are untouched.

## Local development

Python 3.12+ and Node 20+ are required. On Windows, use the `py` launcher
(`python` may be a Microsoft Store alias).

Backend:

```bash
py -m pip install -e ".[dev]"
py -m ruff check .
py -m ruff format --check .
py -m mypy apps/api/risetkit_api packages/core/risetkit_core
py -m pytest apps/api/tests -v
py -m alembic heads
py -m uvicorn risetkit_api.main:app --reload --port 8000
```

Frontend:

```bash
npm ci
npm run lint
npm run typecheck
npm run test
npm run build
npm run dev
```

> **Note:** `risetkit-blueprint/` is the original documentation drop and is kept
> as an archive. The copies at the repository root are the source of truth.

## Architecture

- `packages/core/risetkit_core` — framework-free domain, configuration and
  future application services. This is the shared core used by the API and,
  indirectly (through the REST contract), by the Web UI and future CLI.
- `apps/api/risetkit_api` — thin FastAPI routers, typed schemas, middleware
  and database infrastructure. All public endpoints live under `/api/v1`.
- `apps/web` — React + TypeScript + Tailwind shell using semantic design
  tokens from `DESIGN_SYSTEM.md`. It never calls LLM providers directly and
  stores no provider secrets.
- `migrations/` — Alembic revisions. Schema is never auto-created in
  production.
- Future `cli/` will call `/api/v1` only; it must not access the database.

See [ARCHITECTURE.md](ARCHITECTURE.md), [PRD.md](PRD.md) and
[REPOSITORY_STRUCTURE.md](REPOSITORY_STRUCTURE.md) for the full design.

## Documentation

- [Product Requirements](PRD.md)
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Agent instructions](AGENTS.md)
- [Design system](DESIGN_SYSTEM.md)
- [Repository structure](REPOSITORY_STRUCTURE.md)
- [Architecture decisions](docs/adr/)

## Principles

- Evidence and provenance are first-class.
- Missing information is never guessed.
- Users control their documents and model providers.
- Web and CLI share the same backend workflows.
- Local-first by default; remote model calls are disclosed.
- Human review remains part of academic work.

## License

Planned: MIT. Confirm dependency and asset licenses before public release.
