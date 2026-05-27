from fastapi.testclient import TestClient

from app.main import create_app


def test_health_check() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_incubation_pipeline_returns_scores_and_narratives() -> None:
    payload = {
        "brand_name": "HerbalGlow",
        "category": "Functional Beverage",
        "selling_points": ["Low sugar", "Plant-based"],
        "target_countries": ["SG", "MY"],
    }

    with TestClient(create_app()) as client:
        response = client.post("/api/v1/incubate", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert set(body["market_entry_matrix"]) == {"SG", "MY"}
    assert set(body["market_entry_details"]) == {"SG", "MY"}
    assert body["market_entry_details"]["SG"]["dataset_version"] == "2026.05.local-demo"
    assert len(body["brand_narratives"]) == 2
    assert len(body["gtm_30_day_plan"]) == 3
    assert response.headers["x-cache"] == "miss"


def test_response_includes_request_id_header() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health", headers={"x-request-id": "test-request"})

    assert response.headers["x-request-id"] == "test-request"


def test_repeated_incubation_request_uses_cache() -> None:
    payload = {
        "brand_name": "HerbalGlow",
        "category": "Functional Beverage",
        "selling_points": ["Low sugar", "Plant-based"],
        "target_countries": ["SG"],
    }

    with TestClient(create_app()) as client:
        first_response = client.post("/api/v1/incubate", json=payload)
        second_response = client.post("/api/v1/incubate", json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.headers["x-cache"] == "miss"
    assert second_response.headers["x-cache"] == "hit"


def test_market_data_endpoint_exposes_provenance() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/market-data")

    assert response.status_code == 200
    body = response.json()
    assert body["version"] == "2026.05.local-demo"
    assert body["source_notes"]


def test_metrics_endpoint_reports_cache_state() -> None:
    payload = {
        "brand_name": "HerbalGlow",
        "category": "Functional Beverage",
        "selling_points": ["Low sugar", "Plant-based"],
        "target_countries": ["SG"],
    }

    with TestClient(create_app()) as client:
        client.post("/api/v1/incubate", json=payload)
        client.post("/api/v1/incubate", json=payload)
        response = client.get("/api/v1/metrics")

    assert response.status_code == 200
    body = response.json()
    assert body["cache_hits"] == 1
    assert body["cache_misses"] == 1
    assert body["cache_entries"] == 1
