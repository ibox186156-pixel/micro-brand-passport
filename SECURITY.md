# Security Policy

## Supported Versions

This repository is currently in early open-source development. Security fixes target the latest `main` branch until the project starts publishing tagged releases.

## Reporting a Vulnerability

Please do not open a public issue for sensitive security reports.

For now, report privately through the repository owner or maintainer contact configured on GitHub. A dedicated security contact can be added before the first public release.

## Secret Handling

- Do not commit `.env` files.
- Do not commit API keys, access tokens, cookies, private datasets, customer files, or production logs.
- Use `.env.example` only for placeholder values.
- LLM API keys are read from environment variables and are never logged by the application.

## Deployment Notes

The default runtime is designed for local development and single-node demos:

- In-memory rate limits are not shared across multiple server instances.
- In-memory cache entries are not encrypted and should not store sensitive payloads.
- The demo market dataset is not suitable for regulated financial, legal, medical, or compliance decisions.

Before production use, add persistent secrets management, stricter CORS settings, authenticated admin endpoints, structured audit logs, and a production-grade rate limiter.
