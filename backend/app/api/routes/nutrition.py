from fastapi import APIRouter, HTTPException, Request

from app.api.routes.foods import get_supported_food_reference
from app.core.config import Settings
from app.schemas.nutrition import NutritionRequest, NutritionResponse
from app.services.nutrition_service import calculate_nutrition

router = APIRouter(tags=["nutrition"])


@router.post("/nutrition")
def nutrition(payload: NutritionRequest, request: Request) -> NutritionResponse:
    settings: Settings = request.app.state.settings
    if payload.portion_grams > settings.max_portion_grams:
        raise HTTPException(
            422, f"Portion weight must be at most {settings.max_portion_grams:g} grams."
        )
    food = get_supported_food_reference(request, payload.food_class)
    return calculate_nutrition(food, payload.portion_grams)
