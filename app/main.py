import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.cache import TTLCache
from app.config import get_settings
from app.data_loader import MarketDataset, load_market_dataset
from app.math_engine import MarketMathEngine
from app.middleware import InMemoryRateLimitMiddleware, RequestContextMiddleware
from app.orchestrator import NarrativeProvider, build_country_narratives, build_narrative_provider
from app.schemas import ExecutionResponse, GtmTask, MarketInputPayload, MetricsResponse
from app.telemetry import AppMetrics


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.narrative_provider = build_narrative_provider(settings)
    app.state.response_cache = TTLCache[ExecutionResponse](
        ttl_seconds=settings.cache_ttl_seconds,
        max_entries=settings.cache_max_entries,
    )
    app.state.metrics = AppMetrics()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level.upper())
    app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
    static_dir = Path(__file__).parent / "static"

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        InMemoryRateLimitMiddleware,
        max_requests=settings.rate_limit_requests,
        window_seconds=settings.rate_limit_window_seconds,
    )
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", include_in_schema=False)
    async def dashboard() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name}

    @app.get("/api/v1/market-data", response_model=MarketDataset)
    async def market_data() -> MarketDataset:
        return load_market_dataset()

    @app.get("/api/v1/metrics", response_model=MetricsResponse)
    async def metrics(request: Request) -> MetricsResponse:
        cache: TTLCache[ExecutionResponse] = request.app.state.response_cache
        cache_snapshot = cache.snapshot()
        metrics_snapshot = request.app.state.metrics.snapshot()
        return MetricsResponse(
            total_requests=metrics_snapshot.total_requests,
            total_errors=metrics_snapshot.total_errors,
            cache_hits=metrics_snapshot.cache_hits,
            cache_misses=metrics_snapshot.cache_misses,
            cache_entries=cache_snapshot["entries"],
            cache_max_entries=cache_snapshot["max_entries"],
            cache_ttl_seconds=cache_snapshot["ttl_seconds"],
        )

    @app.post("/api/v1/incubate", response_model=ExecutionResponse)
    async def execute_incubation_pipeline(
        payload: MarketInputPayload,
        request: Request,
        response: Response,
    ) -> ExecutionResponse:
        try:
            cache: TTLCache[ExecutionResponse] = request.app.state.response_cache
            cache_key = build_payload_cache_key(payload)
            cached_response = cache.get(cache_key)
            if cached_response is not None:
                request.app.state.metrics.record_cache_hit()
                response.headers["x-cache"] = "hit"
                return cached_response

            request.app.state.metrics.record_cache_miss()
            response.headers["x-cache"] = "miss"
            provider: NarrativeProvider = request.app.state.narrative_provider
            narratives = await build_country_narratives(payload, provider)

            score_details = {
                narrative.country: MarketMathEngine.calculate_score(
                    country=narrative.country,
                    culture_fit_score=85.0,
                )
                for narrative in narratives
            }
            score_matrix = {
                country: score_detail.score for country, score_detail in score_details.items()
            }

            incubation_response = ExecutionResponse(
                status="success",
                market_entry_matrix=score_matrix,
                market_entry_details=score_details,
                brand_narratives=narratives,
                gtm_30_day_plan=build_gtm_plan(),
            )
            cache.set(cache_key, incubation_response)
            return incubation_response
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Market incubation pipeline failed.",
            ) from exc

    return app


def build_payload_cache_key(payload: MarketInputPayload) -> str:
    return json.dumps(payload.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))


def build_gtm_plan() -> list[GtmTask]:
    return [
        GtmTask(
            days="1-7",
            task="Map local competitors, validate channel fit, and prepare localized PDP assets.",
            target_kpi="Three validated PDP angles and one prioritized launch channel per country.",
        ),
        GtmTask(
            days="8-15",
            task="Seed samples to local KOC profiles and collect short-form content proof points.",
            target_kpi=(
                "At least 20 qualified creator conversations and five usable content drafts."
            ),
        ),
        GtmTask(
            days="16-30",
            task=(
                "Scale the strongest creative angles with paid tests and live-commerce experiments."
            ),
            target_kpi=(
                "First conversion cohort, CTR benchmarks, CAC range, and retention hypotheses."
            ),
        ),
    ]


app = create_app()
