from io import BytesIO
from typing import TYPE_CHECKING

from app.ml.model_loader import ModelConfig

if TYPE_CHECKING:
    from torch import Tensor

SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


class ImageInputError(ValueError):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def preprocess_image(
    content: bytes, config: ModelConfig, *, max_upload_bytes: int, max_image_pixels: int
) -> "Tensor":
    from PIL import Image, ImageOps, UnidentifiedImageError
    from torchvision import transforms

    if not content:
        raise ImageInputError("Choose a nonempty image file.")
    if len(content) > max_upload_bytes:
        raise ImageInputError("The uploaded image exceeds the file size limit.", 413)

    try:
        with Image.open(BytesIO(content)) as probe:
            if probe.format not in SUPPORTED_IMAGE_FORMATS:
                raise ImageInputError("Choose a JPEG, PNG or WebP image.", 415)
            if probe.width * probe.height > max_image_pixels:
                raise ImageInputError(
                    "The image dimensions exceed the decoded pixel limit."
                )
            probe.verify()
        # Pillow requires reopening after verify(). convert() decodes the actual image.
        with Image.open(BytesIO(content)) as image:
            rgb = ImageOps.exif_transpose(image).convert(config.color_mode)
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ImageInputError(
            "The image dimensions exceed the decoded pixel limit."
        ) from error
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as error:
        if isinstance(error, ImageInputError):
            raise
        raise ImageInputError("The uploaded image is invalid or corrupted.") from error

    pipeline = transforms.Compose(
        [
            transforms.Resize(
                (config.image_size, config.image_size),
                interpolation=transforms.InterpolationMode(config.resize),
                antialias=config.antialias,
            ),
            transforms.ToTensor(),
            transforms.Normalize(mean=config.mean, std=config.std),
        ]
    )
    return pipeline(rgb).unsqueeze(0)
