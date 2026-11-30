from app.core.exceptions import AppException
from app.repositories.item_repository import ItemRepository
from app.schemas.item import Item


class ItemService:
    def __init__(self, repository: ItemRepository):
        self.repository = repository

    def listar_itens(self) -> list[dict]:
        return self.repository.listar()

    def criar_item(self, item: Item) -> dict:
        if item.quantidade <= 0:
            raise AppException(
                message="A quantidade deve ser maior que zero.",
                code="INVALID_QUANTITY",
                status_code=400,
            )

        return self.repository.criar(item)

    def consultar_item_por_id(self, item_id: int) -> dict:
        item = self.repository.consultar_por_id(item_id)

        if item is None:
            raise AppException(
                message="Item não encontrado.",
                code="ITEM_NOT_FOUND",
                status_code=404,
            )

        return item
