from typing import ClassVar

from app.data_loader import load_market_dataset
from app.schemas import CountryCode, MarketEntryScore


class MarketMathEngine:
    """Deterministic Market Entry Score calculator."""

    WEIGHTS: ClassVar[dict[str, float]] = {
        "market_size": 0.40,
        "competition_pressure": 0.30,
        "logistics_readiness": 0.30,
    }

    CULTURE_FIT_ALPHA: ClassVar[float] = 0.15
    RISK_BETA: ClassVar[float] = 0.20

    @classmethod
    def calculate_mes(cls, country: CountryCode, culture_fit_score: float) -> float:
        """Calculate a bounded 0-100 market-entry score."""

        return cls.calculate_score(country, culture_fit_score).score

    @classmethod
    def calculate_score(cls, country: CountryCode, culture_fit_score: float) -> MarketEntryScore:
        """Calculate a bounded score and return an explainable breakdown."""

        dataset = load_market_dataset()
        profile = dataset.countries[country]
        bounded_culture_fit = cls._clamp(culture_fit_score)

        base_score = (
            cls.WEIGHTS["market_size"] * profile.market_size
            + cls.WEIGHTS["competition_pressure"] * (100.0 - profile.competition_pressure)
            + cls.WEIGHTS["logistics_readiness"] * profile.logistics_readiness
        )
        final_score = (
            base_score
            + cls.CULTURE_FIT_ALPHA * bounded_culture_fit
            - cls.RISK_BETA * profile.risk_factor
        )
        score = round(cls._clamp(final_score), 2)
        risk_penalty = round(cls.RISK_BETA * profile.risk_factor, 2)

        return MarketEntryScore(
            country=country,
            score=score,
            base_score=round(base_score, 2),
            culture_fit_score=round(bounded_culture_fit, 2),
            risk_penalty=risk_penalty,
            dataset_version=dataset.version,
            explanation=(
                "Score combines weighted market size, inverted competition pressure, logistics "
                "readiness, culture-fit uplift, and risk penalty."
            ),
        )

    @classmethod
    def _clamp(cls, score: float) -> float:
        return max(0.0, min(100.0, score))
