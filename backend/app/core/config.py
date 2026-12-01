from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import Field, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_name: NonEmptyString = "NutriSpecs API"
    app_version: NonEmptyString = "0.1.0"
    app_env: Literal["development", "test", "production"] = "development"
    api_prefix: str = Field(default="/api/v1", pattern=r"^(/[a-zA-Z0-9._~-]+)+$")

    host: NonEmptyString = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
    )

    database_path: Path = Path("data/database/nutrition.db")
    model_path: Path = Path("models/food_model.pth")
    class_names_path: Path = Path("models/class_names.json")
    model_config_path: Path = Path("models/model_config.json")
    training_metrics_path: Path = Path("training/results/training_metrics.json")
    inference_device: str = Field(default="cpu", pattern=r"^(cpu|cuda(:[0-9]+)?)$")
    top_k_predictions: int = Field(default=3, ge=1)
    min_confidence_threshold: float = Field(default=0.65, ge=0, le=1)
    max_image_pixels: int = Field(default=20_000_000, gt=0)
    max_portion_grams: float = Field(default=5000, gt=0, allow_inf_nan=False)
    max_upload_size_mb: int = Field(default=10, gt=0)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @field_validator(
        "database_path",
        "model_path",
        "class_names_path",
        "model_config_path",
        "training_metrics_path",
    )
    @classmethod
    def resolve_backend_path(cls, path: Path) -> Path:
        return (BACKEND_DIR / path.expanduser()).resolve()

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, origins: list[str]) -> list[str]:
        for origin in origins:
            url = urlsplit(origin)
            if (
                url.scheme not in ("http", "https")
                or not url.hostname
                or url.username is not None
                or origin != f"{url.scheme}://{url.netloc}"
                or any(char.isspace() or char in "*\\" for char in origin)
            ):
                raise ValueError("CORS_ORIGINS must contain explicit HTTP(S) origins")
            # Reading the port also validates its format and range.
            _ = url.port
        return origins
