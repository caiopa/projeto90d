import pytest
from fastapi.testclient import TestClient
from app.core.dependencies import criar_llm_service
from app.core.exceptions import AppException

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

    dados = resposta.json()
    erro = dados["error"]

    assert resposta.status_code == 400
    assert erro["code"] == "INVALID_QUANTITY"
    assert erro["message"] == "A quantidade deve ser maior que zero."
    assert erro["status"] == 400
    assert erro["request_id"] is not None


def test_consultar_item_por_id_sucesso(client):
    client.post("/itens", json={"nome": "Notebook", "quantidade": 5})

    resposta = client.get("/itens/1")

    assert resposta.status_code == 200
    assert resposta.json()["id"] == 1
    assert resposta.json()["nome"] == "Notebook"
    assert resposta.json()["quantidade"] == 5


def test_consultar_item_por_id_nao_encontrado(client):
    resposta = client.get("/itens/999")

    assert resposta.status_code == 404
    dados = resposta.json()
    erro = dados["error"]
    assert erro["code"] == "ITEM_NOT_FOUND"
    assert erro["message"] == "Item não encontrado."
    assert erro["status"] == 404
    assert erro["request_id"] is not None


def test_consultar_item_por_id_sqlite(tmp_path):
    database_path = str(tmp_path / "teste_consulta.db")

    app = create_app(
        database_path=database_path,
        use_memory_repository=False,
    )

    with TestClient(app) as client:
        resposta_post = client.post(
            "/itens",
            json={"nome": "Teclado", "quantidade": 3},
        )
        assert resposta_post.status_code == 201
        item_id = resposta_post.json()["id"]

        resposta = client.get(f"/itens/{item_id}")

        assert resposta.status_code == 200
        assert resposta.json()["id"] == item_id
        assert resposta.json()["nome"] == "Teclado"
        assert resposta.json()["quantidade"] == 3


def test_consultar_item_por_id_sqlite_nao_encontrado(tmp_path):
    database_path = str(tmp_path / "teste_consulta_nao_encontrado.db")

    app = create_app(
        database_path=database_path,
        use_memory_repository=False,
    )

    with TestClient(app) as client:
        resposta = client.get("/itens/999")

        assert resposta.status_code == 404
        dados = resposta.json()
        erro = dados["error"]
        assert erro["code"] == "ITEM_NOT_FOUND"
        assert erro["message"] == "Item não encontrado."
        assert erro["status"] == 404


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


def test_api_gera_request_id_automaticamente(client):
    resposta = client.get("/itens")

    request_id = resposta.headers.get("X-Request-ID")

    assert resposta.status_code == 200
    assert request_id is not None
    assert len(request_id) == 36


def test_api_mantem_request_id_valido_enviado_pelo_cliente(client):
    request_id = "12345678-1234-5678-1234-567812345678"

    resposta = client.get(
        "/itens",
        headers={"X-Request-ID": request_id},
    )

    assert resposta.status_code == 200
    assert resposta.headers["X-Request-ID"] == request_id


def test_api_gera_novo_request_id_quando_recebe_id_invalido(client):
    request_id_invalido = "meu-id-invalido"

    resposta = client.get(
        "/itens",
        headers={"X-Request-ID": request_id_invalido},
    )

    request_id_gerado = resposta.headers.get("X-Request-ID")

    assert resposta.status_code == 200
    assert request_id_gerado is not None
    assert request_id_gerado != request_id_invalido
    assert len(request_id_gerado) == 36


def test_api_trata_erro_interno_sem_expor_detalhes():
    app = create_app(use_memory_repository=True)

    def provocar_erro():
        raise RuntimeError("Erro interno secreto para teste")

    app.add_api_route(
        "/erro-teste",
        provocar_erro,
        methods=["GET"],
    )

    with TestClient(app, raise_server_exceptions=False) as client:
        resposta = client.get("/erro-teste")

    dados = resposta.json()
    erro = dados["error"]

    assert resposta.status_code == 500
    assert erro["code"] == "INTERNAL_SERVER_ERROR"
    assert erro["message"] == "Ocorreu um erro interno no servidor."
    assert erro["status"] == 500
    assert erro["request_id"] is not None
    assert "Erro interno secreto para teste" not in resposta.text


def test_bedrock_nao_configurado_retorna_erro_503(monkeypatch):
    monkeypatch.setattr(
        "app.core.dependencies.settings.llm_provider",
        "bedrock",
    )
    monkeypatch.setattr(
        "app.core.dependencies.settings.bedrock_model_id",
        "",
    )

    with pytest.raises(AppException) as erro:
        criar_llm_service()

    assert erro.value.status_code == 503
    assert erro.value.code == "LLM_NOT_CONFIGURED"
    assert erro.value.message == "O modelo Bedrock não está configurado."
