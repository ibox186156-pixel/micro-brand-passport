import json
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field

from app.schemas import CountryCode


class CountryMarketProfile(BaseModel):
    market_size: float = Field(..., ge=0.0, le=100.0)
    competition_pressure: float = Field(..., ge=0.0, le=100.0)
    logistics_readiness: float = Field(..., ge=0.0, le=100.0)
    risk_factor: float = Field(..., ge=0.0, le=100.0)


class MarketDataset(BaseModel):
    version: str
    methodology: str
    source_notes: list[str]
    countries: dict[CountryCode, CountryMarketProfile]


@lru_cache
def load_market_dataset() -> MarketDataset:
    data_path = Path(__file__).parent / "data" / "market_profiles.json"
    raw_data = json.loads(data_path.read_text(encoding="utf-8"))
    return MarketDataset.model_validate(raw_data)
