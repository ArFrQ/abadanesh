import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRoute

from src.config import settings
from src.database import Session
from src.initial_data import create_tables, init_db
from src.routers import login, users


def _configure_logging() -> logging.Logger:
    app_logger = logging.getLogger("src")
    app_logger.setLevel(settings.log_level or "INFO")
    app_logger.propagate = False
    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(levelname)s %(asctime)s - %(name)s : %(message)s")
        )
        app_logger.addHandler(handler)
    return logging.getLogger(__name__)


logger = _configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    logger.info("Starting %s in %s mode", settings.app_name, settings.environment)
    logger.info("Log level: %s", settings.log_level)
    logger.info(
        "Access token expiration: %s minutes", settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    await create_tables()
    async with Session() as session:
        await init_db(db=session)
    yield


def custom_generate_unique_id(route: APIRoute) -> str:
    if route.tags:
        return f"{route.tags[0]}-{route.name}"
    return route.name


IS_PROD = settings.environment == "prod"

app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
    version="0.1.0",
    swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    generate_unique_id_function=custom_generate_unique_id,
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Liveness check endpoint."""
    return {"status": "ok"}


app.include_router(login.router)
app.include_router(users.router)
