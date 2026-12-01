from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Literal, Self

from pydantic import BaseModel, Field, FiniteFloat, TypeAdapter, model_validator

from app.core.config import Settings
from app.schemas.food import CanonicalClass

if TYPE_CHECKING:
    import torch
    from torch import nn


class ModelConfig(BaseModel):
    architecture: Annotated[str, Field(min_length=1)]
    num_classes: Annotated[int, Field(gt=0)]
    image_size: Annotated[int, Field(ge=16)]
    color_mode: Literal["RGB"]
    resize: Literal["bilinear", "bicubic", "nearest"]
    antialias: bool
    mean: tuple[FiniteFloat, FiniteFloat, FiniteFloat]
    std: tuple[FiniteFloat, FiniteFloat, FiniteFloat]

    @model_validator(mode="after")
    def validate_preprocessing(self) -> Self:
        if any(value <= 0 for value in self.std):
            raise ValueError("Normalization standard deviations must be positive")
        if self.resize != "nearest" and not self.antialias:
            raise ValueError(
                "The exported Pillow resize uses antialiasing for bilinear and bicubic"
            )
        return self


class TrainingMetrics(BaseModel):
    classes: tuple[CanonicalClass, ...] | None = None
    best_epoch: int | None = Field(default=None, gt=0)
    best_val_loss: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    test_accuracy: float | None = Field(default=None, ge=0, le=1)
    test_macro_f1: float | None = Field(default=None, ge=0, le=1)


@dataclass(frozen=True)
class LoadedModel:
    model: "nn.Module"
    device: "torch.device"
    config: ModelConfig
    class_names: tuple[str, ...]


def read_class_names(path: Path) -> tuple[str, ...]:
    names = TypeAdapter(tuple[CanonicalClass, ...]).validate_json(path.read_bytes())
    if not names or len(set(names)) != len(names):
        raise ValueError("Model class names must be nonempty and unique")
    return names


def read_model_config(path: Path, class_names: tuple[str, ...]) -> ModelConfig:
    config = ModelConfig.model_validate_json(path.read_bytes())
    if config.num_classes != len(class_names):
        raise ValueError(
            "Exported model configuration and class list have different class counts"
        )
    return config


def read_training_metrics(path: Path, class_names: tuple[str, ...]) -> TrainingMetrics:
    metrics = TrainingMetrics.model_validate_json(path.read_bytes())
    if metrics.classes is not None and metrics.classes != class_names:
        raise ValueError("Training metrics class order does not match class_names.json")
    return metrics


def load_model(
    settings: Settings, class_names: tuple[str, ...], config: ModelConfig
) -> LoadedModel:
    import torch

    from app.ml.model import FoodCNN

    if not settings.model_path.is_file():
        raise FileNotFoundError(f"Trained checkpoint missing: {settings.model_path}")
    device = torch.device(settings.inference_device)
    if device.type == "cuda" and (
        not torch.cuda.is_available()
        or (device.index is not None and device.index >= torch.cuda.device_count())
    ):
        raise RuntimeError(f"Configured inference device {device} is unavailable")

    model = FoodCNN(num_classes=len(class_names))
    checkpoint = torch.load(settings.model_path, map_location="cpu", weights_only=True)
    # The export is a plain state dict. Also accept an explicitly named wrapper.
    state_dict = (
        checkpoint.get("model_state_dict", checkpoint)
        if isinstance(checkpoint, Mapping)
        else None
    )
    if not isinstance(state_dict, Mapping):
        raise TypeError("Checkpoint does not contain a model state dictionary")
    model.load_state_dict(state_dict, strict=True)
    model.to(device).eval()

    with torch.inference_mode():
        logits = model(
            torch.zeros((1, 3, config.image_size, config.image_size), device=device)
        )
    if logits.shape != (1, len(class_names)) or not torch.isfinite(logits).all().item():
        raise ValueError("Model readiness check produced invalid logits")

    return LoadedModel(model, device, config, class_names)


@dataclass(frozen=True)
class ModelRuntime:
    class_names: tuple[str, ...] = ()
    config: ModelConfig | None = None
    metrics: TrainingMetrics | None = None
    loaded: LoadedModel | None = None

    @classmethod
    def start(cls, settings: Settings) -> Self:
        import logging

        logger = logging.getLogger(__name__)
        try:
            names = read_class_names(settings.class_names_path)
        except (OSError, ValueError):
            logger.exception("Could not read exported model classes")
            return cls()

        metrics = None
        try:
            metrics = read_training_metrics(settings.training_metrics_path, names)
        except (OSError, ValueError):
            logger.exception("Could not read exported training metrics")

        config = None
        try:
            config = read_model_config(settings.model_config_path, names)
            loaded = load_model(settings, names, config)
        except Exception:
            # A bad checkpoint or unavailable runtime should leave health and nutrition accessible.
            logger.exception("Model initialization failed")
            return cls(names, config, metrics)

        logger.info(
            "Model ready architecture=%s device=%s classes=%s",
            config.architecture,
            loaded.device,
            len(names),
        )
        return cls(names, config, metrics, loaded)
