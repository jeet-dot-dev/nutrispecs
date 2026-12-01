from io import BytesIO

import pytest
import torch
from PIL import Image

from app.core.config import Settings
from app.ml.model_loader import ModelConfig, read_class_names, read_model_config
from app.ml.preprocessing import ImageInputError, preprocess_image


@pytest.fixture(scope="module")
def config(exported_settings: Settings) -> ModelConfig:
    return read_model_config(
        exported_settings.model_config_path,
        read_class_names(exported_settings.class_names_path),
    )


def image_bytes(fmt: str, mode: str = "RGB", size: tuple[int, int] = (12, 10)) -> bytes:
    buffer = BytesIO()
    Image.new(mode, size).save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.mark.parametrize(
    ("fmt", "mode"),
    [("JPEG", "RGB"), ("PNG", "RGB"), ("WEBP", "RGB"), ("PNG", "L"), ("PNG", "RGBA")],
)
def test_supported_formats_and_color_modes(
    config: ModelConfig, fmt: str, mode: str
) -> None:
    image = preprocess_image(
        image_bytes(fmt, mode), config, max_upload_bytes=10_000, max_image_pixels=500
    )
    assert image.shape == (1, 3, 128, 128)
    assert image.dtype == torch.float32
    assert torch.count_nonzero(image != -1) == 0


@pytest.mark.parametrize(
    ("content", "status"),
    [
        (b"", 400),
        (b"broken image", 400),
        (image_bytes("GIF"), 415),
        (b"a" * 10_001, 413),
    ],
)
def test_image_rejections(config: ModelConfig, content: bytes, status: int) -> None:
    with pytest.raises(ImageInputError) as error:
        preprocess_image(content, config, max_upload_bytes=10_000, max_image_pixels=500)
    assert error.value.status_code == status


def test_rejects_excessive_dimensions(config: ModelConfig) -> None:
    with pytest.raises(ImageInputError, match="pixel limit"):
        preprocess_image(
            image_bytes("PNG", size=(40, 40)),
            config,
            max_upload_bytes=10_000,
            max_image_pixels=500,
        )


def test_applies_exif_orientation(config: ModelConfig) -> None:
    source = Image.new("RGB", (4, 2), color="red")
    source.paste("blue", (2, 0, 4, 2))
    exif = Image.Exif()
    exif[274] = 6  # Rotate stored pixels clockwise.
    buffer = BytesIO()
    source.save(buffer, format="PNG", exif=exif)
    image = preprocess_image(
        buffer.getvalue(), config, max_upload_bytes=10_000, max_image_pixels=500
    )[0]
    assert image[0, 0, 64] > image[2, 0, 64]
    assert image[0, -1, 64] < image[2, -1, 64]
