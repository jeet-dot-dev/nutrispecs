from pathlib import Path

import pytest
import torch
from fastapi.testclient import TestClient

from app.ml.model import FoodCNN
from app.ml.model_loader import ModelRuntime, read_class_names

EXPECTED_CLASS_ORDER = (
    "samosa",
    "pizza",
    "burger",
    "idli",
    "masala_dosa",
    "jalebi",
    "fried_rice",
    "momos",
    "butter_naan",
    "dhokla",
)


def test_exported_checkpoint_runs_in_eval_mode(inference_client: TestClient) -> None:
    runtime: ModelRuntime = inference_client.app.state.model_runtime
    loaded = runtime.loaded
    assert loaded is not None
    assert isinstance(loaded.model, FoodCNN)
    assert loaded.model.training is False
    assert loaded.class_names == EXPECTED_CLASS_ORDER
    with torch.inference_mode():
        logits = loaded.model(torch.zeros(1, 3, 128, 128))
    assert logits.shape == (1, 10)
    assert torch.isfinite(logits).all()


def test_duplicate_classes_are_rejected(tmp_path: Path) -> None:
    classes = tmp_path / "class_names.json"
    classes.write_text('["pizza", "pizza"]')
    with pytest.raises(ValueError, match="unique"):
        read_class_names(classes)


def test_model_metadata_is_read_from_exports(inference_client: TestClient) -> None:
    response = inference_client.get("/api/v1/model/info")
    assert response.status_code == 200
    payload = response.json()
    assert payload["class_names"] == list(EXPECTED_CLASS_ORDER)
    assert payload["image_size"] == 128
    assert payload["num_classes"] == 10
    assert payload["pretrained_weights_used"] is False
    assert payload["best_epoch"] == 23
    assert payload["best_val_loss"] == pytest.approx(0.7972667854885722)
    assert payload["test_accuracy"] == pytest.approx(0.7278617710583153)
    assert payload["macro_f1"] == pytest.approx(0.7208104783099012)
