from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.controllers.item_controller import criar_item_controller
from app.core.config import settings
from app.core.database import criar_tabelas
from app.repositories.item_repository import ItemRepository
from app.repositories.memory_item_repository import MemoryItemRepository
from app.services.item_service import ItemService


def create_app(
    database_path: str | None = None,
    use_memory_repository: bool | None = None,
) -> FastAPI:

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

    if use_memory_repository:
        repository = MemoryItemRepository()
    else:
        repository = ItemRepository(database_path)

    service = ItemService(repository)

    app.include_router(criar_item_controller(service))

    return app


app = create_app()
