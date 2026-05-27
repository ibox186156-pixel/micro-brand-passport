# Micro-Brand Passport

Micro-Brand Passport is a FastAPI service for evaluating Southeast Asia market-entry readiness for small consumer brands. It combines a transparent Market Entry Score, country-specific localization narratives, and a structured 30-day go-to-market plan.

The project is intentionally built as an open-source portfolio-grade backend: typed contracts, async orchestration, deterministic fallbacks, testable scoring logic, and clear API boundaries.

## Core Capabilities

- Quantifies market-entry health with an explainable MES model.
- Generates country-level brand narratives for SG, MY, and ID.
- Produces a practical 30-day GTM plan.
- Runs without an LLM key in deterministic mock mode.
- Supports OpenAI-compatible LLM API calls through environment variables.
- Ships with a browser dashboard at `/`.
- Exposes market data provenance and lightweight runtime metrics.
- Uses in-process TTL caching for repeated local requests.

## Market Entry Score

```text
MES = sum(W_i * S_i) + alpha * C - beta * R
```

Where:

- `W_i` is the normalized weight for each base indicator.
- `S_i` is the country indicator score.
- `C` is the culture-fit score.
- `R` is the compliance and geopolitical risk factor.
- `alpha` and `beta` control reward and penalty strength.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Or use the project commands:

```bash
make install
make dev
```

Open:

- Dashboard: `http://127.0.0.1:8000`
- API docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/incubate \
  -H "Content-Type: application/json" \
  -d @examples/incubate-request.json
```

## Optional LLM Mode

Create `.env` from `.env.example`, then set:

```bash
ENABLE_LLM=true
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://your-provider.example/v1
LLM_MODEL=your-model-name
```

The service uses `AsyncOpenAI`, so network calls do not block the FastAPI event loop.
LLM responses are requested as JSON and validated with Pydantic before they reach the API response.

## API Surface

- `GET /` serves the dashboard.
- `GET /health` checks service readiness.
- `GET /api/v1/market-data` returns the active versioned market dataset.
- `GET /api/v1/metrics` returns local counters for requests, errors, and cache usage.
- `POST /api/v1/incubate` runs the market-entry workflow.

Repeated incubation requests include an `x-cache` response header with `hit` or `miss`.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
mypy app
```

Or run the full local quality gate:

```bash
make quality
```

## Docker

```bash
docker build -t micro-brand-passport .
docker run --rm -p 8000:8000 micro-brand-passport
```

## Personal Computer Defaults

The project is enterprise-shaped but local-friendly:

- LLM calls are disabled by default.
- A deterministic provider makes demos and tests free to run.
- Rate limiting uses in-memory storage, so no Redis is required.
- Response caching uses in-memory TTL storage, so no database is required.
- Market data ships as a local JSON file for easy review and replacement.
- Docker is optional, not required for daily development.

## Repository Standard

This repository is designed to grow toward a high-star open-source standard. The next milestones are:

- Replace demo market data with cited, versioned country data.
- Add richer structured logs and dashboard-ready metrics.
- Add persisted evaluation datasets for prompt and scoring quality.
- Add one-click cloud deployment templates.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Contributing](CONTRIBUTING.md)
- [Privacy](PRIVACY.md)
- [Security](SECURITY.md)
- [Third-Party Notices](THIRD_PARTY_NOTICES.md)
- [Open Source Readiness Review](docs/OPEN_SOURCE_READINESS.md)
- [GitHub Release Checklist](docs/GITHUB_RELEASE_CHECKLIST.md)
