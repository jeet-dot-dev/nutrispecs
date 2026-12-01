import logging
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from pydantic_settings import SettingsError
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from app.api.routes import foods, health, model_info, nutrition, predict
from app.core.config import Settings
from app.core.logging import configure_logging
from app.db.connection import initialize_database
from app.ml.model_loader import ModelRuntime
from app.schemas.health import RootResponse

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    if settings is None:
        try:
            settings = Settings()
        except (SettingsError, ValidationError):
            configure_logging("ERROR")
            logger.exception("Invalid backend configuration")
            raise

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        config: Settings = application.state.settings
        configure_logging(config.log_level)
        logger.info(
            "Starting application environment=%s version=%s",
            config.app_env,
            config.app_version,
        )
        try:
            initialize_database(config.database_path)
        except (OSError, sqlite3.Error):
            logger.exception("Database initialization failed")
        else:
            logger.info("SQLite schema initialized")

        application.state.model_runtime = await run_in_threadpool(
            ModelRuntime.start, config
        )
        try:
            yield
        finally:
            application.state.model_runtime = ModelRuntime()
            logger.info("Application shut down")

    application = FastAPI(
        title=settings.app_name,
        description="Local API for food recognition and portion-based nutritional estimation.",
        version=settings.app_version,
        lifespan=lifespan,
    )
    application.state.settings = settings
    application.state.model_runtime = ModelRuntime()
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    for route in (health, predict, foods, nutrition, model_info):
        application.include_router(route.router, prefix=settings.api_prefix)

    @application.exception_handler(RequestValidationError)
    async def invalid_request(
        request: Request, error: RequestValidationError
    ) -> JSONResponse:
        # Validation errors may contain input values such as NaN that JSON cannot represent.
        details = [
            {key: item[key] for key in ("type", "loc", "msg")}
            for item in error.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": details})

    @application.exception_handler(sqlite3.Error)
    async def database_unavailable(
        request: Request, error: sqlite3.Error
    ) -> JSONResponse:
        logger.error("Nutrition database request failed", exc_info=error)
        return JSONResponse(
            status_code=503,
            content={"detail": "The nutrition database is unavailable."},
        )

    @application.get("/", tags=["health"])
    def root() -> RootResponse:
        return RootResponse(name=settings.app_name, version=settings.app_version)

    return application


app = create_app()
