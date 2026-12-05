# ADR-001: Modular monolith for MVP

- Status: Accepted (baseline from ARCHITECTURE.md §1)
- Context: One small team, local-first self-hosted research workspace.
- Decision: A single FastAPI process with logical Python packages (`core`,
  `api`, later `agent`/`providers`/`sources`/`documents`). No service split.
- Consequences: Simple local development and testing; split only when measured
  scale justifies it.
