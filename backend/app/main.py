import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.domain.exceptions import DomainError
from app.presentation.routers.auth_router import router as auth_router
from app.presentation.routers.dashboard_router import router as dashboard_router
from app.presentation.routers.notificacoes_router import router as notificacoes_router
from app.presentation.routers.produtos_router import router as produtos_router
from app.presentation.routers.usuarios_router import router as usuarios_router
from app.presentation.routers.ws_router import router as ws_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    configure_logging(debug=settings.debug)
    logger.info("Iniciando %s no ambiente '%s'", settings.app_name, settings.app_env)
    yield
    logger.info("Encerrando %s", settings.app_name)


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()

    application = FastAPI(
        title=cfg.app_name,
        version="2.0.0",
        description="API REST e WebSocket em Clean Architecture + MVC + POO com SQLAlchemy 2.0.",
        lifespan=lifespan,
    )
    application.state.settings = cfg

    application.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )

    @application.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": "Erro de validação nos dados enviados.", "errors": exc.errors()},
        )

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Erro interno não tratado: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Erro interno do servidor."},
        )

    @application.get("/health", tags=["Health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok", "service": cfg.app_name, "version": "2.0.0"}

    application.include_router(auth_router)
    application.include_router(usuarios_router)
    application.include_router(produtos_router)
    application.include_router(dashboard_router)
    application.include_router(notificacoes_router)
    application.include_router(ws_router)

    return application


app = create_app()
