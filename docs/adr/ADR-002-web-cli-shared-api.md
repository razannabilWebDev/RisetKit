# ADR-002: Web and CLI share the REST API

- Status: Accepted (baseline from ARCHITECTURE.md §2, §8)
- Context: Two clients must produce identical research behaviour.
- Decision: All workflows are exposed under `/api/v1`. Web consumes it through
  `lib/api.ts`; the future CLI consumes it via an HTTP client. Neither imports
  domain or database code.
- Consequences: One source of truth for validation and application services;
  contract changes are versioned.
