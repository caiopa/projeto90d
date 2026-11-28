from app.repositories.item_repository import ItemRepository
from app.schemas.item import Item


class ItemService:
    def __init__(self, repository: ItemRepository):
        self.repository = repository

    def listar_itens(self) -> list[dict]:
        return self.repository.listar()

    def criar_item(self, item: Item) -> dict:
        if item.quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")

        return self.repository.criar(item)
