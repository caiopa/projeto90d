from fastapi import APIRouter, HTTPException

from app.schemas.item import Item
from app.services.item_service import ItemService


def criar_item_controller(service: ItemService) -> APIRouter:
    router = APIRouter()

    @router.get("/itens")
    def listar_itens():
        return service.listar_itens()

    @router.post("/itens", status_code=201)
    def criar_item(item: Item):
        try:
            return service.criar_item(item)
        except ValueError as erro:
            raise HTTPException(
                status_code=400,
                detail=str(erro),
            )

    return router
