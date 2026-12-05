# First OpenCode Session — Implementation Checklist

Use this after reviewing `AGENTS.md`.

## Task 1: Inspect and plan
- [ ] Inspect repository and git status.
- [ ] Confirm Python and Node versions available.
- [ ] Propose minimal monorepo tooling.
- [ ] Do not implement all modules at once.

## Task 2: Foundation vertical slice
- [ ] FastAPI app with `/api/v1/health`.
- [ ] React app with a minimal RisetKit shell.
- [ ] PostgreSQL service and first migration.
- [ ] Docker Compose health checks.
- [ ] `.env.example` and safe `.gitignore`.
- [ ] Backend/frontend lint and test commands.
- [ ] CI workflow.

## Task 3: Verify
- [ ] Build containers from a clean state.
- [ ] Confirm web can reach API.
- [ ] Confirm database health and migration.
- [ ] Run unit tests and frontend checks.
- [ ] Inspect diff and confirm no secrets.

Do not start literature search, PDF processing, or agent workflows until this foundation slice is stable.
