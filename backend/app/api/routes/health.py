import logging
import sqlite3

from fastapi import APIRouter, Request

from app.core.config import Settings
from app.db.food_repository import get_available_food_classes
from app.ml.model_loader import ModelRuntime
from app.schemas.health import DatabaseStatus, HealthResponse, ModelStatus

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get("/health")
def health(request: Request) -> HealthResponse:
    settings: Settings = request.app.state.settings
    runtime: ModelRuntime = request.app.state.model_runtime
    try:
        existing = get_available_food_classes(settings.database_path)
        missing = [name for name in runtime.class_names if name not in existing]
        database = DatabaseStatus(
            connected=True,
            food_count=len(existing),
            nutrition_data_ready=bool(runtime.class_names) and not missing,
            missing_classes=missing,
        )
    except (OSError, sqlite3.Error):
        logger.exception("Database health check failed")
        database = DatabaseStatus(
            connected=False, missing_classes=list(runtime.class_names)
        )

    try:
        artifact_available = all(
            path.is_file()
            for path in (
                settings.model_path,
                settings.class_names_path,
                settings.model_config_path,
            )
        )
    except OSError:
        logger.exception("Model artifact check failed")
        artifact_available = False

    loaded = runtime.loaded
    return HealthResponse(
        status="healthy"
        if loaded is not None and database.nutrition_data_ready
        else "degraded",
        version=settings.app_version,
        database=database,
        model=ModelStatus(
            artifact_available=artifact_available,
            loaded=loaded is not None,
            architecture=runtime.config.architecture if runtime.config else None,
            device=str(loaded.device) if loaded else None,
            num_classes=len(runtime.class_names),
        ),
    )
