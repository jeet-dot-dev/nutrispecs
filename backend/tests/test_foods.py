from fastapi.testclient import TestClient

from tests.test_model_loading import EXPECTED_CLASS_ORDER


def test_catalog_preserves_order_and_reports_nutrition(
    nutrition_client: TestClient,
) -> None:
    response = nutrition_client.get("/api/v1/foods")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 10
    assert [food["class_name"] for food in body["foods"]] == list(EXPECTED_CLASS_ORDER)
    assert body["foods"][0]["nutrition_available"] is True
    assert body["foods"][0]["typical_serving_grams"] is None
    assert body["foods"][1]["nutrition_available"] is False


def test_individual_food_returns_reference(nutrition_client: TestClient) -> None:
    result = nutrition_client.get("/api/v1/foods/samosa")
    assert result.status_code == 200
    assert result.json()["calories_per_100g"] == 225
    assert result.json()["source_food_name"] == "Test record"


def test_missing_and_unsupported_foods(nutrition_client: TestClient) -> None:
    for name in ("idli", "unknown"):
        assert nutrition_client.get(f"/api/v1/foods/{name}").status_code == 404
