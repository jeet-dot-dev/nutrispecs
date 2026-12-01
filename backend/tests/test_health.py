from fastapi.testclient import TestClient

from app.core.config import Settings

HEALTH_URL = "/api/v1/health"


def test_root(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "name": "NutriSpecs API",
        "version": "0.1.0",
        "status": "running",
    }


def test_health_starts_with_empty_database_and_without_model(
    client: TestClient,
) -> None:
    response = client.get(HEALTH_URL)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"]["connected"] is True
    assert body["database"]["food_count"] == 0
    assert body["database"]["nutrition_data_ready"] is False
    assert len(body["database"]["missing_classes"]) == 10
    assert body["model"] == {
        "artifact_available": False,
        "loaded": False,
        "architecture": "FoodCNN_v1",
        "device": None,
        "num_classes": 10,
    }


def test_health_detects_database_loss(client: TestClient, settings: Settings) -> None:
    settings.database_path.unlink()
    response = client.get(HEALTH_URL)
    assert response.status_code == 200
    assert response.json()["database"]["connected"] is False
    assert not settings.database_path.exists()


def test_health_reports_loaded_cpu_model(inference_client: TestClient) -> None:
    body = inference_client.get(HEALTH_URL).json()
    assert body["model"]["artifact_available"] is True
    assert body["model"]["loaded"] is True
    assert body["model"]["device"] == "cpu"
    assert body["status"] == "degraded"  # The isolated database is empty.


def test_cors_allows_posts_only_from_configured_origins(client: TestClient) -> None:
    request_headers = {
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Content-Type",
    }
    allowed = client.options("/api/v1/nutrition", headers=request_headers)
    blocked = client.options(
        "/api/v1/nutrition",
        headers={**request_headers, "Origin": "https://example.org"},
    )
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == request_headers["Origin"]
    assert blocked.status_code == 400
    assert "access-control-allow-origin" not in blocked.headers
