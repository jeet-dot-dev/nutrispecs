from typing import Literal

from pydantic import BaseModel, Field


class DatabaseStatus(BaseModel):
    connected: bool
    food_count: int = 0
    nutrition_data_ready: bool = False
    missing_classes: list[str] = Field(default_factory=list)


class ModelStatus(BaseModel):
    artifact_available: bool
    loaded: bool
    architecture: str | None = None
    device: str | None = None
    num_classes: int = 0


class HealthResponse(BaseModel):
    status: Literal["healthy", "degraded"]
    version: str
    database: DatabaseStatus
    model: ModelStatus


class RootResponse(BaseModel):
    name: str
    version: str
    status: Literal["running"] = "running"
