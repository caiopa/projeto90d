import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Cria um banco temporário para os testes
    banco_teste = tmp_path / "teste.db"

    def conectar_teste():
        conexao = sqlite3.connect(banco_teste)
        conexao.row_factory = sqlite3.Row
        return conexao

    # Substitui a conexão original pela conexão de teste
    monkeypatch.setattr(main, "conectar_banco", conectar_teste)

    # Cria a tabela no banco temporário
    conexao = conectar_teste()

    conexao.execute("""
        CREATE TABLE itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()

    return TestClient(main.app)


# TESTE 1: verificar se o GET funciona
def test_listar_itens(client):
    resposta = client.get("/itens")

    assert resposta.status_code == 200
    assert resposta.json() == []


# TESTE 2: verificar se o POST cadastra um item
def test_cadastrar_item(client):
    resposta = client.post("/itens", json={"nome": "Notebook", "quantidade": 5})

    assert resposta.status_code == 201
    assert resposta.json()["nome"] == "Notebook"
    assert resposta.json()["quantidade"] == 5


# TESTE 3: verificar se a API rejeita quantidade inválida
def test_cadastrar_item_quantidade_invalida(client):
    resposta = client.post("/itens", json={"nome": "Mouse", "quantidade": 0})

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == ("A quantidade deve ser maior que zero.")
