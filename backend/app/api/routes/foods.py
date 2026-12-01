from fastapi import APIRouter, HTTPException, Request

from app.core.config import Settings
from app.db.food_repository import get_all_foods, get_food_by_class_name
from app.ml.model_loader import ModelRuntime
from app.schemas.food import FoodRecord, FoodsResponse, FoodSummary

router = APIRouter(tags=["foods"])


def get_supported_classes(request: Request) -> tuple[str, ...]:
    runtime: ModelRuntime = request.app.state.model_runtime
    if not runtime.class_names:
        raise HTTPException(503, "The supported food catalog is unavailable.")
    return runtime.class_names


def food_summary(class_name: str, food: FoodRecord | None) -> FoodSummary:
    return FoodSummary(
        class_name=class_name,
        display_name=food.display_name
        if food
        else class_name.replace("_", " ").title(),
        nutrition_available=food is not None,
        typical_serving_grams=food.typical_serving_grams if food else None,
    )


def get_supported_food_reference(request: Request, class_name: str) -> FoodRecord:
    if class_name not in get_supported_classes(request):
        raise HTTPException(404, "This food category is not supported.")

    settings: Settings = request.app.state.settings
    reference = get_food_by_class_name(settings.database_path, class_name)
    if reference is None:
        raise HTTPException(
            404, "Verified nutritional data is unavailable for this food."
        )
    return reference


@router.get("/foods")
def get_foods(request: Request) -> FoodsResponse:
    supported = get_supported_classes(request)
    settings: Settings = request.app.state.settings
    records = get_all_foods(settings.database_path)
    return FoodsResponse(
        total=len(supported),
        foods=[food_summary(name, records.get(name)) for name in supported],
    )


@router.get("/foods/{class_name}")
def food_reference(class_name: str, request: Request) -> FoodRecord:
    return get_supported_food_reference(request, class_name)
