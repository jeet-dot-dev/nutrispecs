from typing import overload

from app.schemas.food import FoodRecord, NutritionPer100g
from app.schemas.nutrition import CalorieRange, NutritionResponse

DISCLAIMER = (
    "Nutrition values are estimates based on the selected food category, reference recipe "
    "and user-provided portion weight. Actual nutritional content may vary with "
    "ingredients and preparation."
)


@overload
def scale_nutrient(value: float, factor: float) -> float: ...


@overload
def scale_nutrient(value: None, factor: float) -> None: ...


def scale_nutrient(value: float | None, factor: float) -> float | None:
    return None if value is None else round(value * factor, 2)


def calculate_nutrition(food: FoodRecord, portion_grams: float) -> NutritionResponse:
    factor = portion_grams / 100
    calorie_range = None
    if (
        food.calories_min_per_100g is not None
        and food.calories_max_per_100g is not None
    ):
        calorie_range = CalorieRange(
            minimum_kcal=scale_nutrient(food.calories_min_per_100g, factor),
            maximum_kcal=scale_nutrient(food.calories_max_per_100g, factor),
        )

    return NutritionResponse(
        food_class=food.class_name,
        display_name=food.display_name,
        portion_grams=portion_grams,
        calories_kcal=scale_nutrient(food.calories_per_100g, factor),
        protein_g=scale_nutrient(food.protein_per_100g, factor),
        carbohydrates_g=scale_nutrient(food.carbohydrates_per_100g, factor),
        fat_g=scale_nutrient(food.fat_per_100g, factor),
        fiber_g=scale_nutrient(food.fiber_per_100g, factor),
        calorie_range_kcal=calorie_range,
        nutrition_per_100g=NutritionPer100g.model_validate(food.model_dump()),
        source=food.source,
        source_food_name=food.source_food_name,
        recipe_variant=food.recipe_variant,
        disclaimer=DISCLAIMER,
    )
