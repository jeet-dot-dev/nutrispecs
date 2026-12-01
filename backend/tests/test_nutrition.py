import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.db.food_repository import upsert_foods
from app.schemas.food import FoodRecord

NUTRITION = "/api/v1/nutrition"


@pytest.mark.parametrize("grams", [100, 200, 50, 125.5, 5000])
def test_portion_scaling(nutrition_client: TestClient, grams: float) -> None:
    response = nutrition_client.post(
        NUTRITION, json={"food_class": "samosa", "portion_grams": grams}
    )
    assert response.status_code == 200
    result = response.json()
    factor = grams / 100
    assert result["portion_grams"] == grams
    assert result["calories_kcal"] == round(225 * factor, 2)
    assert result["protein_g"] == round(9 * factor, 2)
    assert result["carbohydrates_g"] == round(30 * factor, 2)
    assert result["fat_g"] == round(8 * factor, 2)
    assert result["fiber_g"] is None
    assert result["calorie_range_kcal"] == {
        "minimum_kcal": round(200 * factor, 2),
        "maximum_kcal": round(250 * factor, 2),
    }
    assert result["nutrition_per_100g"]["calories_per_100g"] == 225
    assert result["source"] == "pytest synthetic arithmetic fixture"


def test_missing_calorie_range_stays_null(
    nutrition_client: TestClient, settings: Settings, test_food: FoodRecord
) -> None:
    record = test_food.model_copy(
        update={"calories_min_per_100g": None, "calories_max_per_100g": None}
    )
    upsert_foods(settings.database_path, [record])
    response = nutrition_client.post(
        NUTRITION, json={"food_class": "samosa", "portion_grams": 100}
    )
    assert response.json()["calorie_range_kcal"] is None


@pytest.mark.parametrize(
    "value",
    ["0", "-2", "5000.01", "NaN", "Infinity", "-Infinity", "true", '"100"', "null"],
)
def test_invalid_portions_are_rejected(
    nutrition_client: TestClient, value: str
) -> None:
    response = nutrition_client.post(
        NUTRITION,
        content=f'{{"food_class": "samosa", "portion_grams": {value}}}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.parametrize("food", ["unknown", "idli"])
def test_unknown_or_unavailable_food(nutrition_client: TestClient, food: str) -> None:
    assert (
        nutrition_client.post(
            NUTRITION, json={"food_class": food, "portion_grams": 100}
        ).status_code
        == 404
    )
