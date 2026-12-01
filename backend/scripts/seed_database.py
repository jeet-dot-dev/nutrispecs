import argparse
import csv
from pathlib import Path

from app.core.config import Settings
from app.db.connection import initialize_database
from app.db.food_repository import get_food_count, upsert_foods
from app.ml.model_loader import read_class_names
from app.schemas.food import FoodRecord
from scripts.prepare_nutrition_data import (
    CSV_COLUMNS,
    CSV_PATH,
    MAPPING_PATH,
    RAW_WORKBOOK,
    prepare_foods,
)


def seed_database(
    database: Path, csv_path: Path, reviewed_foods: list[FoodRecord]
) -> int:
    with csv_path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != list(CSV_COLUMNS):
            raise ValueError("Nutrition CSV does not match the processed schema")
        foods = [
            FoodRecord.model_validate(
                {key: value if value != "" else None for key, value in row.items()}
            )
            for row in reader
        ]

    if foods != reviewed_foods:
        raise ValueError(
            "Nutrition CSV differs from the verified workbook and label records"
        )
    initialize_database(database)
    upsert_foods(database, foods)
    return len(foods)


def main() -> None:
    settings = Settings()
    parser = argparse.ArgumentParser(
        description="Import verified nutrition records into SQLite."
    )
    parser.add_argument("--database", type=Path, default=settings.database_path)
    parser.add_argument("--csv", type=Path, default=CSV_PATH)
    parser.add_argument("--workbook", type=Path, default=RAW_WORKBOOK)
    parser.add_argument("--mapping", type=Path, default=MAPPING_PATH)
    options = parser.parse_args()

    names = read_class_names(settings.class_names_path)
    reviewed = prepare_foods(options.workbook, options.mapping, names)
    count = seed_database(options.database, options.csv, reviewed)
    print(
        f"Upserted {count} verified foods. Database contains {get_food_count(options.database)} records."
    )


if __name__ == "__main__":
    main()
