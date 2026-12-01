from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.schemas.food import CanonicalClass

UNCERTAIN_FOOD_MESSAGE = (
    "Unable to recognize a supported food. Please upload a clear food image."
)


class FoodPrediction(BaseModel):
    class_name: CanonicalClass
    display_name: str
    confidence: Annotated[float, Field(ge=0, le=1)]
    nutrition_available: bool


class RecognizedPredictionResponse(BaseModel):
    status: Literal["recognized"] = "recognized"
    predicted_food: FoodPrediction
    top_predictions: list[FoodPrediction]
    requires_confirmation: Literal[True] = True
    warning: str | None = None


class UncertainPredictionResponse(BaseModel):
    status: Literal["uncertain"] = "uncertain"
    message: str = UNCERTAIN_FOOD_MESSAGE
    predicted_food: None = None
    top_predictions: list[FoodPrediction] = Field(default_factory=list, max_length=0)
    requires_confirmation: Literal[True] = True


PredictionResponse = Annotated[
    RecognizedPredictionResponse | UncertainPredictionResponse,
    Field(discriminator="status"),
]
