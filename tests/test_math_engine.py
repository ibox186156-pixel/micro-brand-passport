from app.math_engine import MarketMathEngine


def test_mes_scores_are_bounded() -> None:
    assert MarketMathEngine.calculate_mes("SG", 999.0) <= 100.0
    assert MarketMathEngine.calculate_mes("ID", -999.0) >= 0.0


def test_mes_rewards_culture_fit() -> None:
    low_fit = MarketMathEngine.calculate_mes("MY", 30.0)
    high_fit = MarketMathEngine.calculate_mes("MY", 90.0)

    assert high_fit > low_fit


def test_score_breakdown_contains_dataset_version() -> None:
    score = MarketMathEngine.calculate_score("SG", 85.0)

    assert score.country == "SG"
    assert score.dataset_version == "2026.05.local-demo"
    assert score.base_score > 0.0
    assert score.risk_penalty == 2.0
