# GitHub Release Checklist

Use this checklist before publishing the repository.

## Repository Metadata

- [ ] Repository name and description are clear.
- [ ] Topics are added, such as `fastapi`, `pydantic`, `market-intelligence`, `llm`, `dashboard`.
- [ ] README quickstart works on a clean machine.
- [ ] License is visible on GitHub.

## Safety

- [ ] No `.env` file is committed.
- [ ] No API keys, passwords, tokens, cookies, private keys, or production logs are committed.
- [ ] No personal data is committed.
- [ ] No private company data, customer records, proprietary reports, or contracts are committed.
- [ ] No third-party images, fonts, datasets, or copied articles are committed without documented compatible licensing.
- [ ] Demo market data is labeled as demo calibration, not authoritative market research.

## Engineering Quality

- [ ] `make quality` passes.
- [ ] Dashboard loads at `http://127.0.0.1:8000`.
- [ ] `/api/v1/incubate` returns scores, details, narratives, and a GTM plan.
- [ ] `/api/v1/market-data` exposes dataset version and source notes.
- [ ] `/api/v1/metrics` exposes local counters.
- [ ] Docker build succeeds.

## GitHub Presentation

- [ ] Add a dashboard screenshot to the README if desired.
- [ ] Ensure issue templates and PR template are present.
- [ ] Ensure `SECURITY.md`, `PRIVACY.md`, and `THIRD_PARTY_NOTICES.md` are present.
- [ ] Create the first release tag only after a clean quality run.
