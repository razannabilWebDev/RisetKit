# ADR-003: Local filesystem for original PDFs

- Status: Accepted (baseline from ARCHITECTURE.md §9)
- Context: Documents must remain on the self-hosted instance by default.
- Decision: Original PDFs live under `RISETKIT_DATA_DIR`, outside the web root.
  PostgreSQL stores metadata, chunks and job state.
- Consequences: Simple local-first deployment; requires explicit backup of the
  data volume. Implemented in Milestone 2.
