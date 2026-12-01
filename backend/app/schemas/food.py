from typing import Annotated, Self

from pydantic import BaseModel, Field, model_validator

CanonicalClass = Annotated[
    str, Field(pattern=r"^[a-z0-9]+(?:_[a-z0-9]+)*$", max_length=80)
]
Nutrient = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class NutritionPer100g(BaseModel):
    calories_per_100g: Nutrient
    protein_per_100g: Nutrient | None = None
    carbohydrates_per_100g: Nutrient | None = None
    fat_per_100g: Nutrient | None = None
    fiber_per_100g: Nutrient | None = None
    calories_min_per_100g: Nutrient | None = None
    calories_max_per_100g: Nutrient | None = None

    @model_validator(mode="after")
    def validate_calorie_range(self) -> Self:
        low = self.calories_min_per_100g
        high = self.calories_max_per_100g
        if (low is not None or high is not None) and (
            low is None or high is None or not low <= self.calories_per_100g <= high
        ):
            raise ValueError(
                "Both calorie bounds must contain the reference kcal value"
            )
        return self


class FoodRecord(NutritionPer100g):
    class_name: CanonicalClass
    display_name: Annotated[str, Field(min_length=1)]
    typical_serving_grams: Annotated[float, Field(gt=0, allow_inf_nan=False)] | None = (
        None
    )
    source: Annotated[str, Field(min_length=1)]
    source_food_name: str | None = None
    recipe_variant: str | None = None


class FoodSummary(BaseModel):
    class_name: CanonicalClass
    display_name: str
    nutrition_available: bool
    typical_serving_grams: float | None


class FoodsResponse(BaseModel):
    total: int
    foods: list[FoodSummary]
