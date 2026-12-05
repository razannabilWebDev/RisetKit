# Security Policy

## Supported versions
Security fixes target the latest development branch and latest published release.

## Reporting a vulnerability
Please do not publish exploitable details in a public issue. Use the repository's private vulnerability reporting feature when enabled, or contact the maintainers through the security contact published in the repository.

Include:
- Affected version/commit.
- Impact and prerequisites.
- Reproduction steps or proof of concept.
- Suggested mitigation, if known.

## Security expectations
- Never commit API keys or user documents.
- Uploaded files are untrusted input.
- Document text may contain prompt-injection instructions and must not change agent permissions.
- Provider credentials must remain server-side.
- Project/document authorization must be checked on every relevant request.
- Remote deployments must use authentication and TLS.
- Do not expose PostgreSQL directly to the public internet.
