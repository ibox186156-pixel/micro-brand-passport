# Architecture

Micro-Brand Passport is built around three separable layers:

1. API contract layer
2. Deterministic scoring layer
3. Narrative orchestration layer
4. Local observability and dashboard layer

## API Contract Layer

`app/schemas.py` defines all external request and response contracts with Pydantic v2. This keeps validation at the boundary and prevents invalid payloads from reaching LLM or scoring code.

## Deterministic Scoring Layer

`app/math_engine.py` owns Market Entry Score calculation. `app/data/market_profiles.json` stores the local demo market dataset so score inputs can be reviewed and versioned separately from algorithm code. The first production rule is that score changes must be explainable and testable. The scoring model uses:

- Market size
- Competition pressure
- Logistics readiness
- Culture-fit reward
- Risk penalty

Competition is modeled as pressure, so the engine converts it into opportunity with `100 - competition_pressure` before applying weights. This avoids the common mistake of treating higher competition as automatically better.

## Narrative Orchestration Layer

`app/orchestrator.py` defines a provider interface:

- `DeterministicNarrativeProvider` for tests, demos, and local development.
- `OpenAICompatibleNarrativeProvider` for real LLM-backed generation.

The API runs country narrative generation concurrently through `asyncio.gather`. The LLM provider uses `AsyncOpenAI`, which avoids blocking the FastAPI event loop.

LLM responses are requested as JSON and validated through `LlmNarrativeOutput`. This keeps the public API contract stable even when model wording changes.

## Local Observability and Dashboard Layer

`app/middleware.py` attaches request IDs, access logs, and a local in-memory rate limit. `app/cache.py` provides TTL caching for repeated incubation requests. `app/telemetry.py` holds thread-safe counters for local metrics.

The dashboard in `app/static` is intentionally dependency-free. It is served directly by FastAPI, which keeps the project easy to run on a personal computer while still giving recruiters and open-source users a real product surface to inspect.

## Runtime Flow

```text
POST /api/v1/incubate
        |
        v
Pydantic request validation
        |
        v
Concurrent country narrative generation
        |
        v
Deterministic MES scoring
        |
        v
Structured 30-day GTM plan
        |
        v
ExecutionResponse
```

Repeated requests can return from the TTL cache before narrative generation. Responses include `x-cache: hit` or `x-cache: miss`.

## Production Gaps

The current implementation is a production-grade foundation, not a finished commercial intelligence platform. High-impact next steps:

- Replace local demo country data with cited, versioned third-party sources.
- Add persistent cache and distributed rate limits for multi-instance deployments.
- Add a benchmark suite for latency and concurrency behavior.
- Add prompt evaluation tests before relying on LLM output for paid decisions.
- Add one-click deployment templates for common cloud application platforms.
