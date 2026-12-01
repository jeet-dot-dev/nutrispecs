import pytest
from fastapi.testclient import TestClient

from app.api.routes import predict as prediction_route
from app.core.config import BACKEND_DIR, Settings
from app.services.prediction_service import PredictionScore, predict_food
from tests.test_model_loading import EXPECTED_CLASS_ORDER
from tests.test_preprocessing import image_bytes

PREDICT = "/api/v1/predict"
REAL_PHOTO = BACKEND_DIR.parent / "frontend/public/images/chicken-biryani.webp"


def submit(client: TestClient, image: bytes):
    return client.post(PREDICT, files={"file": ("photo.webp", image, "image/webp")})


def test_prediction_uses_actual_model_consistently(
    inference_client: TestClient,
) -> None:
    content = REAL_PHOTO.read_bytes()
    settings = inference_client.app.state.settings
    model = inference_client.app.state.model_runtime.loaded
    assert model is not None
    expected = predict_food(content, model, settings)
    assert len(expected) == 3
    assert len({item.class_name for item in expected}) == 3
    assert all(item.class_name in EXPECTED_CLASS_ORDER for item in expected)
    scores = [item.confidence for item in expected]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= score <= 1 for score in scores)

    response = submit(inference_client, content)
    assert response.status_code == 200
    body = response.json()
    assert body["requires_confirmation"] is True
    if scores[0] < settings.min_confidence_threshold:
        assert body["status"] == "uncertain"
        assert body["predicted_food"] is None
        assert body["top_predictions"] == []
    else:
        assert body["status"] == "recognized"
        predictions = body["top_predictions"]
        assert body["predicted_food"] == predictions[0]
        assert [item["class_name"] for item in predictions] == [
            item.class_name for item in expected
        ]
        assert [item["confidence"] for item in predictions] == pytest.approx(
            scores, abs=1e-6
        )
        assert not any(item["nutrition_available"] for item in predictions)


@pytest.mark.parametrize(
    ("score", "threshold", "expected_status"),
    [
        (0.64999, 0.65, "uncertain"),
        (0.65, 0.65, "recognized"),
        (0.75, 0.80, "uncertain"),
    ],
)
def test_confidence_gate(
    inference_client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    score: float,
    threshold: float,
    expected_status: str,
) -> None:
    monkeypatch.setenv("MIN_CONFIDENCE_THRESHOLD", str(threshold))
    configured = Settings(_env_file=None)
    monkeypatch.setattr(
        inference_client.app.state.settings,
        "min_confidence_threshold",
        configured.min_confidence_threshold,
    )
    monkeypatch.setattr(
        prediction_route,
        "predict_food",
        lambda content, model, settings: [
            PredictionScore("idli", score),
            PredictionScore("samosa", 0.10),
            PredictionScore("dhokla", 0.05),
        ],
    )

    response = submit(inference_client, image_bytes("PNG"))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == expected_status
    assert body["requires_confirmation"] is True
    if expected_status == "uncertain":
        assert (
            body["message"]
            == "Unable to recognize a supported food. Please upload a clear food image."
        )
        assert body["predicted_food"] is None
        assert body["top_predictions"] == []
    else:
        assert body["predicted_food"]["class_name"] == "idli"
        assert body["predicted_food"]["confidence"] == score
        assert len(body["top_predictions"]) == 3


def test_default_confidence_threshold(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MIN_CONFIDENCE_THRESHOLD", raising=False)
    assert Settings(_env_file=None).min_confidence_threshold == 0.65


@pytest.mark.parametrize(
    ("image", "status"),
    [
        (b"bad file", 400),
        (b"", 400),
        (image_bytes("GIF"), 415),
        (b"x" * (10 * 1024 * 1024 + 1), 413),
        (b"x" * (11 * 1024 * 1024), 413),
    ],
)
def test_prediction_rejects_invalid_uploads(
    inference_client: TestClient, image: bytes, status: int
) -> None:
    assert submit(inference_client, image).status_code == status


def test_missing_file_field(inference_client: TestClient) -> None:
    response = inference_client.post(
        PREDICT, files={"wrong_field": ("photo.png", image_bytes("PNG"), "image/png")}
    )
    assert response.status_code == 422


def test_prediction_unavailable_without_checkpoint(client: TestClient) -> None:
    assert submit(client, image_bytes("PNG")).status_code == 503
