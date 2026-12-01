from collections.abc import Iterable
from pathlib import Path

from app.db.connection import database_connection
from app.schemas.food import FoodRecord

FOOD_COLUMNS = tuple(FoodRecord.model_fields)
SELECT_FOODS = f"SELECT {', '.join(FOOD_COLUMNS)} FROM foods"


def get_all_foods(path: Path) -> dict[str, FoodRecord]:
    with database_connection(path, read_only=True) as connection:
        return {
            row["class_name"]: FoodRecord.model_validate(dict(row))
            for row in connection.execute(f"{SELECT_FOODS} ORDER BY class_name")
        }


def get_food_by_class_name(path: Path, class_name: str) -> FoodRecord | None:
    with database_connection(path, read_only=True) as connection:
        row = connection.execute(
            f"{SELECT_FOODS} WHERE class_name = ?", (class_name,)
        ).fetchone()
    return FoodRecord.model_validate(dict(row)) if row is not None else None


def get_food_count(path: Path) -> int:
    with database_connection(path, read_only=True) as connection:
        return connection.execute("SELECT COUNT(*) FROM foods").fetchone()[0]


def get_available_food_classes(path: Path) -> set[str]:
    with database_connection(path, read_only=True) as connection:
        return {
            row["class_name"]
            for row in connection.execute("SELECT class_name FROM foods")
        }


def upsert_foods(path: Path, foods: Iterable[FoodRecord]) -> None:
    columns = ", ".join(FOOD_COLUMNS)
    parameters = ", ".join(f":{name}" for name in FOOD_COLUMNS)
    updates = ", ".join(
        f"{name} = excluded.{name}" for name in FOOD_COLUMNS if name != "class_name"
    )

    with database_connection(path) as connection:
        connection.executemany(
            f"INSERT INTO foods ({columns}) VALUES ({parameters}) "
            f"ON CONFLICT(class_name) DO UPDATE SET {updates}",
            (food.model_dump() for food in foods),
        )
