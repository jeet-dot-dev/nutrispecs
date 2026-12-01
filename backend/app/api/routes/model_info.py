from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.ml.model_loader import ModelRuntime

router = APIRouter(tags=["model"])


class ModelInfo(BaseModel):
    architecture: str
    num_classes: int
    class_names: tuple[str, ...]
    image_size: int
    training_approach: Literal["supervised_custom_cnn_from_scratch"] = (
        "supervised_custom_cnn_from_scratch"
    )
    pretrained_weights_used: Literal[False] = False
    best_epoch: int | None
    best_val_loss: float | None
    test_accuracy: float | None
    macro_f1: float | None


@router.get("/model/info")
def model_info(request: Request) -> ModelInfo:
    """Exported test-set metrics use fractions. Per-image scores come from /predict."""
    runtime: ModelRuntime = request.app.state.model_runtime
    if runtime.config is None:
        raise HTTPException(503, "Exported model information is unavailable.")
    # Training approach comes from the project's documented Colab training run.
    metrics = runtime.metrics
    return ModelInfo(
        architecture=runtime.config.architecture,
        num_classes=runtime.config.num_classes,
        class_names=runtime.class_names,
        image_size=runtime.config.image_size,
        best_epoch=metrics.best_epoch if metrics else None,
        best_val_loss=metrics.best_val_loss if metrics else None,
        test_accuracy=metrics.test_accuracy if metrics else None,
        macro_f1=metrics.test_macro_f1 if metrics else None,
    )
