from app.services.item_service import ItemService
from app.repositories.memory_item_repository import MemoryItemRepository
from app.schemas.item import Item
import pytest


def test_criar_item_sem_banco():
    repository = MemoryItemRepository()
    service = ItemService(repository)

    item = Item(nome="Notebook", quantidade=5)

    resultado = service.criar_item(item)

    assert resultado["id"] == 1
    assert resultado["nome"] == "Notebook"
    assert resultado["quantidade"] == 5


def test_listar_itens_sem_banco():
    repository = MemoryItemRepository()
    service = ItemService(repository)

    item = Item(nome="Mouse", quantidade=10)
    service.criar_item(item)

    resultado = service.listar_itens()

    assert len(resultado) == 1
    assert resultado[0]["nome"] == "Mouse"


def test_quantidade_deve_ser_maior_que_zero():
    repository = MemoryItemRepository()
    service = ItemService(repository)

    item = Item(nome="Teclado", quantidade=0)

    with pytest.raises(ValueError, match="A quantidade deve ser maior que zero."):
        service.criar_item(item)
