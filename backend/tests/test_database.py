import sqlite3
from pathlib import Path

import pytest

from app.db.connection import database_connection, initialize_database
from app.db.food_repository import (
    get_all_foods,
    get_available_food_classes,
    get_food_by_class_name,
    get_food_count,
)
from app.schemas.food import FoodRecord
from scripts.prepare_nutrition_data import write_csv
from scripts.seed_database import seed_database


def test_schema_and_idempotent_seeding(tmp_path: Path, test_food: FoodRecord) -> None:
    database = tmp_path / "database" / "nutrition.db"
    csv = tmp_path / "nutrition.csv"
    write_csv(csv, [test_food])
    assert seed_database(database, csv, [test_food]) == 1
    assert seed_database(database, csv, [test_food]) == 1
    assert get_food_count(database) == 1
    assert get_available_food_classes(database) == {"samosa"}
    assert get_all_foods(database) == {"samosa": test_food}
    assert get_food_by_class_name(database, "samosa") == test_food
    assert get_food_by_class_name(database, "missing") is None
    assert get_food_by_class_name(database, "' OR 1=1 --") is None


def test_seeding_rejects_unreviewed_csv(tmp_path: Path, test_food: FoodRecord) -> None:
    csv = tmp_path / "nutrition.csv"
    database = tmp_path / "nutrition.db"
    write_csv(csv, [test_food.model_copy(update={"calories_per_100g": 230})])
    with pytest.raises(ValueError, match="differs"):
        seed_database(database, csv, [test_food])
    assert not database.exists()


def test_phase_one_table_migrates_without_losing_data(tmp_path: Path) -> None:
    database = tmp_path / "nutrition.db"
    with database_connection(database) as connection:
        connection.execute("""
            CREATE TABLE foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL,
                calories_per_100g REAL NOT NULL CHECK (calories_per_100g >= 0),
                protein_per_100g REAL,
                carbohydrates_per_100g REAL,
                fat_per_100g REAL,
                fiber_per_100g REAL,
                typical_serving_grams REAL,
                source TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute(
            """INSERT INTO foods (id, class_name, display_name, calories_per_100g, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (12, "legacy_food", "Legacy test fixture", 100, "test", "2026-01-01"),
        )

    initialize_database(database)
    initialize_database(database)
    with database_connection(database) as connection:
        row = connection.execute("SELECT * FROM foods").fetchone()
        assert row["id"] == 12
        assert row["created_at"] == "2026-01-01"
        for field in (
            "recipe_variant",
            "source_food_name",
            "calories_min_per_100g",
            "calories_max_per_100g",
        ):
            assert row[field] is None
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "UPDATE foods SET calories_min_per_100g = ?, calories_max_per_100g = ? WHERE id = ?",
                (110, 140, 12),
            )
