import logging
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.controllers.bedrock_controller import criar_bedrock_controller
from app.controllers.item_controller import criar_item_controller
from app.core.aws import criar_cliente_bedrock
from app.core.config import settings
from app.core.database import criar_tabelas
from app.core.exceptions import AppException
from app.core.logging_config import configurar_logging
from app.core.request_id import registrar_middleware_request_id
from app.repositories.bedrock_repository import BedrockRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.memory_item_repository import MemoryItemRepository
from app.services.bedrock_service import BedrockService
from app.services.item_service import ItemService


@lru_cache(maxsize=1)
def criar_bedrock_service() -> BedrockService:
    if not settings.bedrock_model_id:
        raise AppException(
            message="O serviço Bedrock não está configurado.",
            code="BEDROCK_NOT_CONFIGURED",
            status_code=503,
        )

    client = criar_cliente_bedrock()

    repository = BedrockRepository(
        bedrock_client=client,
        model_id=settings.bedrock_model_id,
    )

    return BedrockService(repository)


def create_app(
    database_path: str | None = None,
    use_memory_repository: bool | None = None,
) -> FastAPI:

    configurar_logging()

    database_path = database_path or settings.database_path

    if use_memory_repository is None:
        use_memory_repository = settings.use_memory_repository

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if not use_memory_repository:
            criar_tabelas(database_path)
        yield

    app = FastAPI(
        title="Minha API de Itens",
        lifespan=lifespan,
    )

    # Registra o middleware de identificação das requisições
    registrar_middleware_request_id(app)

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException,
    ):
        request_id = getattr(request.state, "request_id", None)

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "status": exc.status_code,
                    "request_id": request_id,
                }
            },
        )

    @app.exception_handler(Exception)
    async def internal_exception_handler(
        request: Request,
        exc: Exception,
    ):
        request_id = getattr(request.state, "request_id", None)

        logger = logging.getLogger(__name__)

        logger.exception(
            "Erro interno não tratado",
            extra={"request_id": request_id},
        )

        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "Ocorreu um erro interno no servidor.",
                    "status": 500,
                    "request_id": request_id,
                }
            },
        )

    if use_memory_repository:
        repository = MemoryItemRepository()
    else:
        repository = ItemRepository(database_path)

    service = ItemService(repository)

    app.include_router(criar_item_controller(service))

    # Registra as rotas de integração com o Bedrock
    app.include_router(criar_bedrock_controller(criar_bedrock_service))

    return app


app = create_app()
