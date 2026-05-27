from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

CountryCode = Literal["SG", "MY", "ID"]


class MarketInputPayload(BaseModel):
    """Client payload for a market-entry incubation run."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "brand_name": "HerbalGlow",
                "category": "Functional Beverage",
                "selling_points": ["Low sugar", "Plant-based ingredients"],
                "target_countries": ["SG", "MY"],
            }
        }
    )

    brand_name: str = Field(..., min_length=2, max_length=80)
    category: str = Field(..., min_length=2, max_length=80)
    selling_points: list[str] = Field(..., min_length=1, max_length=8)
    target_countries: list[CountryCode] = Field(..., min_length=1, max_length=3)

    @field_validator("selling_points")
    @classmethod
    def selling_points_must_be_meaningful(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values if value.strip()]
        if not cleaned:
            raise ValueError("At least one non-empty selling point is required.")
        return cleaned


class PersonaNarrative(BaseModel):
    country: CountryCode
    localized_positioning: str
    pdp_hero_copy: str
    risk_warning: str


class LlmNarrativeOutput(BaseModel):
    localized_positioning: str = Field(..., min_length=20, max_length=1_200)
    pdp_hero_copy: str = Field(..., min_length=20, max_length=1_200)
    risk_warning: str = Field(..., min_length=20, max_length=1_200)


class MarketEntryScore(BaseModel):
    country: CountryCode
    score: float
    base_score: float
    culture_fit_score: float
    risk_penalty: float
    dataset_version: str
    explanation: str


class GtmTask(BaseModel):
    days: str
    task: str
    target_kpi: str


class ExecutionResponse(BaseModel):
    status: Literal["success"]
    market_entry_matrix: dict[CountryCode, float]
    market_entry_details: dict[CountryCode, MarketEntryScore]
    brand_narratives: list[PersonaNarrative]
    gtm_30_day_plan: list[GtmTask]


class MetricsResponse(BaseModel):
    total_requests: int
    total_errors: int
    cache_hits: int
    cache_misses: int
    cache_entries: int
    cache_max_entries: int
    cache_ttl_seconds: int
