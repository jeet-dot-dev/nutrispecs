from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, Request
from python_multipart.exceptions import MultipartParseError
from python_multipart.multipart import parse_options_header
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser
from starlette.requests import ClientDisconnect

from app.api.routes.foods import food_summary
from app.core.config import Settings
from app.db.food_repository import get_all_foods
from app.ml.model_loader import LoadedModel, ModelRuntime
from app.ml.preprocessing import ImageInputError
from app.schemas.prediction import (
    FoodPrediction,
    PredictionResponse,
    RecognizedPredictionResponse,
    UncertainPredictionResponse,
)
from app.services.prediction_service import predict_food

router = APIRouter(tags=["prediction"])
MULTIPART_OVERHEAD_BYTES = 64 * 1024


class UploadTooLarge(MultiPartException):
    pass


async def read_upload(request: Request, max_bytes: int) -> bytes:
    media_type, _ = parse_options_header(request.headers.get("content-type"))
    if media_type != b"multipart/form-data":
        raise HTTPException(422, "Send one multipart image in the file field.")

    async def bounded_stream() -> AsyncIterator[bytes]:
        total = 0
        try:
            async for chunk in request.stream():
                total += len(chunk)
                if total > max_bytes + MULTIPART_OVERHEAD_BYTES:
                    raise UploadTooLarge(
                        "The uploaded image exceeds the file size limit."
                    )
                yield chunk
        except ClientDisconnect as error:
            raise MultiPartException("The upload was interrupted.") from error

    parser = MultiPartParser(
        request.headers, bounded_stream(), max_files=1, max_fields=0
    )
    try:
        form = await parser.parse()
    except UploadTooLarge as error:
        raise HTTPException(413, error.message) from error
    except (MultiPartException, MultipartParseError) as error:
        raise HTTPException(
            422, "Send one valid multipart image in the file field."
        ) from error

    try:
        file = form.get("file")
        if not isinstance(file, UploadFile):
            raise HTTPException(422, "Send one multipart image in the file field.")
        content = await file.read(max_bytes + 1)
        if len(content) > max_bytes:
            raise HTTPException(413, "The uploaded image exceeds the file size limit.")
        return content
    finally:
        await form.close()


def classify(
    content: bytes, loaded: LoadedModel, settings: Settings
) -> PredictionResponse:
    scores = predict_food(content, loaded, settings)
    if scores[0].confidence < settings.min_confidence_threshold:
        return UncertainPredictionResponse()

    records = get_all_foods(settings.database_path)
    predictions = []
    for score in scores:
        food = food_summary(score.class_name, records.get(score.class_name))
        predictions.append(
            FoodPrediction(
                class_name=score.class_name,
                display_name=food.display_name,
                confidence=score.confidence,
                nutrition_available=food.nutrition_available,
            )
        )

    return RecognizedPredictionResponse(
        predicted_food=predictions[0], top_predictions=predictions
    )


@router.post(
    "/predict",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["file"],
                        "properties": {"file": {"type": "string", "format": "binary"}},
                    }
                }
            },
        }
    },
    responses={
        400: {"description": "Invalid image"},
        413: {"description": "File too large"},
        415: {"description": "Unsupported image format"},
        422: {"description": "Invalid upload"},
        503: {"description": "Prediction service unavailable"},
    },
)
async def predict(request: Request) -> PredictionResponse:
    settings: Settings = request.app.state.settings
    runtime: ModelRuntime = request.app.state.model_runtime
    if runtime.loaded is None:
        raise HTTPException(
            503, "The trained food classification model is unavailable."
        )
    content = await read_upload(request, settings.max_upload_bytes)
    try:
        return await run_in_threadpool(classify, content, runtime.loaded, settings)
    except ImageInputError as error:
        raise HTTPException(error.status_code, str(error)) from error
