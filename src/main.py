import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute

from src.auth.router import router as auth_router
from src.core.config import settings
from src.core.database import Session
from src.core.exceptions import AppError
from src.core.init_db import create_tables, init_db
from src.core.logging import configure_logging
from src.users.router import router as users_router

configure_logging()
logger = logging.getLogger(__name__)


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


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Liveness check endpoint."""
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(users_router)
