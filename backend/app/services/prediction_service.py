from dataclasses import dataclass

from app.core.config import Settings
from app.ml.model_loader import LoadedModel
from app.ml.preprocessing import preprocess_image


@dataclass(frozen=True)
class PredictionScore:
    class_name: str
    confidence: float


def predict_food(
    content: bytes, loaded: LoadedModel, settings: Settings
) -> list[PredictionScore]:
    import torch

    image = preprocess_image(
        content,
        loaded.config,
        max_upload_bytes=settings.max_upload_bytes,
        max_image_pixels=settings.max_image_pixels,
    ).to(loaded.device)

    with torch.inference_mode():
        logits = loaded.model(image)
        if not torch.isfinite(logits).all().item():
            raise RuntimeError("Model returned non-finite logits")
        probabilities = torch.softmax(logits, dim=1)
        count = min(settings.top_k_predictions, len(loaded.class_names))
        scores, indices = torch.topk(probabilities[0], count)

    return [
        PredictionScore(loaded.class_names[index], score)
        for score, index in zip(scores.tolist(), indices.tolist(), strict=True)
    ]
