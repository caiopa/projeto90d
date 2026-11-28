import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    banco_teste = tmp_path / "teste.db"

    app = create_app(str(banco_teste))

    with TestClient(app) as test_client:
        yield test_client


def test_listar_itens(client):
    resposta = client.get("/itens")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_cadastrar_item(client):
    resposta = client.post(
        "/itens",
        json={"nome": "Notebook", "quantidade": 5},
    )

    assert resposta.status_code == 201
    assert resposta.json()["nome"] == "Notebook"
    assert resposta.json()["quantidade"] == 5


def test_cadastrar_item_quantidade_invalida(client):
    resposta = client.post(
        "/itens",
        json={"nome": "Mouse", "quantidade": 0},
    )

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == ("A quantidade deve ser maior que zero.")


def test_api_utiliza_repositorio_em_memoria():
    app = create_app(use_memory_repository=True)

    with TestClient(app) as client:
        resposta = client.post(
            "/itens",
            json={"nome": "Mouse", "quantidade": 5},
        )

        assert resposta.status_code == 201

        resposta_lista = client.get("/itens")

        assert resposta_lista.status_code == 200
        assert len(resposta_lista.json()) == 1
        assert resposta_lista.json()[0]["nome"] == "Mouse"


def test_api_utiliza_repositorio_sqlite(tmp_path):
    database_path = str(tmp_path / "teste.db")

    app = create_app(
        database_path=database_path,
        use_memory_repository=False,
    )

    with TestClient(app) as client:
        resposta = client.post(
            "/itens",
            json={"nome": "Teclado", "quantidade": 3},
        )

        assert resposta.status_code == 201

        resposta_lista = client.get("/itens")

        assert resposta_lista.status_code == 200
        assert len(resposta_lista.json()) == 1
        assert resposta_lista.json()[0]["nome"] == "Teclado"
