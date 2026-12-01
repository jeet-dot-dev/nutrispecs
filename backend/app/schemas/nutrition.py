from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.food import CanonicalClass, Nutrient, NutritionPer100g

Portion = Annotated[float, Field(strict=True, gt=0, allow_inf_nan=False)]


class NutritionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    food_class: CanonicalClass
    portion_grams: Portion


class CalorieRange(BaseModel):
    minimum_kcal: Nutrient
    maximum_kcal: Nutrient


class NutritionResponse(BaseModel):
    food_class: CanonicalClass
    display_name: str
    portion_grams: Portion
    calories_kcal: Nutrient
    protein_g: Nutrient | None
    carbohydrates_g: Nutrient | None
    fat_g: Nutrient | None
    fiber_g: Nutrient | None
    calorie_range_kcal: CalorieRange | None
    nutrition_per_100g: NutritionPer100g
    source: str
    source_food_name: str | None
    recipe_variant: str | None
    disclaimer: str
