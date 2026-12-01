import argparse
import csv
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal

from openpyxl import load_workbook
from pydantic import BaseModel, Field, TypeAdapter

from app.core.config import BACKEND_DIR, Settings
from app.ml.model_loader import read_class_names
from app.schemas.food import CanonicalClass, FoodRecord, Nutrient, NutritionPer100g

PROCESSED = BACKEND_DIR / "data/processed"
RAW_WORKBOOK = BACKEND_DIR / "data/raw/nutrition_dataset.xlsx"
MAPPING_PATH = PROCESSED / "food_mapping.json"
CSV_PATH = PROCESSED / "nutrition.csv"
INDB = "INDB 2024.11"
CSV_COLUMNS = (
    "class_name",
    "display_name",
    "calories_per_100g",
    "protein_per_100g",
    "carbohydrates_per_100g",
    "fat_per_100g",
    "fiber_per_100g",
    "typical_serving_grams",
    "source",
    "source_food_name",
    "recipe_variant",
    "calories_min_per_100g",
    "calories_max_per_100g",
)
NUTRIENT_COLUMNS = {
    "protein_per_100g": "protein_g",
    "carbohydrates_per_100g": "carb_g",
    "fat_per_100g": "fat_g",
    "fiber_per_100g": "fibre_g",
}


class LabelNutrition(BaseModel):
    source_weight_grams: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    calories_kcal: Nutrient
    protein_g: Nutrient | None = None
    carbohydrates_g: Nutrient | None = None
    fat_g: Nutrient | None = None
    fiber_g: Nutrient | None = None

    def per_100g(self) -> NutritionPer100g:
        factor = 100 / self.source_weight_grams
        return NutritionPer100g(
            calories_per_100g=self.calories_kcal * factor,
            protein_per_100g=None
            if self.protein_g is None
            else self.protein_g * factor,
            carbohydrates_per_100g=(
                None if self.carbohydrates_g is None else self.carbohydrates_g * factor
            ),
            fat_per_100g=None if self.fat_g is None else self.fat_g * factor,
            fiber_per_100g=None if self.fiber_g is None else self.fiber_g * factor,
        )


class FoodMapping(BaseModel):
    display_name: str
    source_food_name: str | None = None
    source_record_id: str | None = None
    source_dataset: str | None = None
    source_url: str | None = None
    nutrition_basis: Literal["per_100g"] = "per_100g"
    recipe_variant: str | None = None
    review_status: Literal["verified", "pending", "missing", "ambiguous", "invalid"]
    match_type: Literal["exact", "alternative_name", "recipe_variant"] | None = None
    label_nutrients: LabelNutrition | None = None
    typical_serving_grams: float | None = None

    @property
    def source_reference(self) -> str:
        if not all(
            (
                self.source_dataset,
                self.source_record_id,
                self.source_url,
                self.source_food_name,
            )
        ):
            raise ValueError(
                "Verified mappings must specify a source, record ID, URL and food name"
            )
        return f"{self.source_dataset} | {self.source_record_id} | {self.source_url}"


def read_mapping(path: Path, class_names: tuple[str, ...]) -> dict[str, FoodMapping]:
    mappings = TypeAdapter(dict[CanonicalClass, FoodMapping]).validate_json(
        path.read_bytes()
    )
    if set(mappings) != set(class_names):
        raise ValueError("The mapping must contain exactly the exported model classes")
    seen_ids = set()
    for name, mapping in mappings.items():
        if mapping.review_status == "verified":
            source = mapping.source_reference
            if source in seen_ids:
                raise ValueError(f"Duplicate source record mapped to {name}")
            seen_ids.add(source)
    return mappings


def read_indb(path: Path) -> dict[str, dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["Sheet1"].values
        headers = [str(value).strip().lower() for value in next(rows)]
        required = {
            "food_code",
            "food_name",
            "energy_kj",
            "energy_kcal",
            "unit_serving_energy_kcal",
            *NUTRIENT_COLUMNS.values(),
        }
        if not required.issubset(headers):
            raise ValueError("Workbook does not have the expected INDB 2024.11 columns")
        records = {}
        for values in rows:
            row = dict(zip(headers, values, strict=True))
            identifier = row["food_code"]
            if identifier is None:
                continue
            if identifier in records:
                raise ValueError(f"Duplicate workbook food code {identifier}")
            records[identifier] = row
        return records
    finally:
        workbook.close()


def number(value: object) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise TypeError("Expected a numeric worksheet value")
    return float(value)


def indb_nutrition(record: dict) -> NutritionPer100g:
    # INDB 2024.11 stores per-serving values under separate unit_serving_* columns.
    kcal = number(record["energy_kcal"])
    if kcal is None:
        kj = number(record["energy_kj"])
        kcal = kj / 4.184 if kj is not None else None

    return NutritionPer100g(
        calories_per_100g=kcal,
        **{field: number(record[column]) for field, column in NUTRIENT_COLUMNS.items()},
    )


def prepare_foods(
    workbook: Path, mapping_path: Path, class_names: tuple[str, ...]
) -> list[FoodRecord]:
    mappings = read_mapping(mapping_path, class_names)
    indb = read_indb(workbook)
    foods = []
    for name in class_names:
        mapping = mappings[name]
        if mapping.review_status != "verified":
            print(f"{name}: {mapping.review_status}")
            continue

        try:
            if mapping.source_dataset == INDB:
                record = indb.get(mapping.source_record_id)
                if (
                    record is None
                    or record["food_name"].strip() != mapping.source_food_name
                ):
                    raise ValueError(
                        "The workbook record ID and reviewed recipe name must match"
                    )
                nutrients = indb_nutrition(record)
            else:
                if mapping.label_nutrients is None:
                    raise ValueError(
                        "A supplemental label must provide verified nutrients"
                    )
                nutrients = mapping.label_nutrients.per_100g()

            foods.append(
                FoodRecord(
                    **nutrients.model_dump(),
                    class_name=name,
                    display_name=mapping.display_name,
                    typical_serving_grams=mapping.typical_serving_grams,
                    source=mapping.source_reference,
                    source_food_name=mapping.source_food_name,
                    recipe_variant=mapping.recipe_variant,
                )
            )
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid verified record for {name}: {error}") from error
    return foods


def write_csv(path: Path, foods: list[FoodRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as output:
        temporary_path = Path(output.name)
        try:
            writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            writer.writerows(food.model_dump() for food in foods)
            output.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare verified per-100g nutrition records."
    )
    parser.add_argument("--workbook", type=Path, default=RAW_WORKBOOK)
    parser.add_argument("--mapping", type=Path, default=MAPPING_PATH)
    parser.add_argument("--output", type=Path, default=CSV_PATH)
    options = parser.parse_args()
    names = read_class_names(Settings().class_names_path)
    foods = prepare_foods(options.workbook, options.mapping, names)
    write_csv(options.output, foods)
    print(f"Wrote {len(foods)} of {len(names)} foods to {options.output}")


if __name__ == "__main__":
    main()
