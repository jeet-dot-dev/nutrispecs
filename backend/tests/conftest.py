from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.db.food_repository import upsert_foods
from app.main import create_app
from app.schemas.food import FoodRecord


@pytest.fixture(scope="session")
def exported_settings(tmp_path_factory: pytest.TempPathFactory) -> Settings:
    return Settings(
        _env_file=None,
        database_path=tmp_path_factory.mktemp("model-tests") / "nutrition.db",
        inference_device="cpu",
    )


@pytest.fixture
def settings(exported_settings: Settings, tmp_path: Path) -> Settings:
    return Settings(
        _env_file=None,
        app_name="NutriSpecs API",
        app_version="0.1.0",
        app_env="test",
        api_prefix="/api/v1",
        cors_origins=["http://localhost:3000"],
        database_path=tmp_path / "database" / "nutrition.db",
        model_path=tmp_path / "models" / "food_model.pth",
        class_names_path=exported_settings.class_names_path,
        model_config_path=exported_settings.model_config_path,
        training_metrics_path=exported_settings.training_metrics_path,
        max_portion_grams=5000,
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def inference_client(exported_settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(exported_settings)) as test_client:
        yield test_client


@pytest.fixture
def test_food() -> FoodRecord:
    # These fixture-only values are deliberately independent of the real recipes.
    return FoodRecord(
        class_name="samosa",
        display_name="Synthetic samosa fixture",
        calories_per_100g=225,
        protein_per_100g=9,
        carbohydrates_per_100g=30,
        fat_per_100g=8,
        calories_min_per_100g=200,
        calories_max_per_100g=250,
        source="pytest synthetic arithmetic fixture",
        source_food_name="Test record",
        recipe_variant="Synthetic",
    )


@pytest.fixture
def nutrition_client(
    client: TestClient, settings: Settings, test_food: FoodRecord
) -> TestClient:
    upsert_foods(settings.database_path, [test_food])
    return client
