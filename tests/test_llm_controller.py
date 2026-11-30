from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.controllers.llm_controller import criar_llm_controller
from app.core.dependencies import criar_llm_service
from app.repositories.llm.base import LLMMessage, LLMResponse
from app.schemas.llm_schema import AnaliseProfissional


def criar_cliente_teste(service):
    app = FastAPI()

    app.include_router(criar_llm_controller())

    app.dependency_overrides[criar_llm_service] = lambda: service

    return TestClient(app)


def test_gerar_resposta_com_sucesso():
    service = MagicMock()

    service.gerar_resposta.return_value = {
        "text": "Resposta gerada pela IA.",
        "input_tokens": 10,
        "output_tokens": 20,
        "total_tokens": 30,
    }

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/gerar-resposta",
        json={
            "prompt": "Explique o que é Python.",
            "max_tokens": 500,
            "temperature": 0.7,
        },
    )

    assert resposta.status_code == 200

    assert resposta.json() == {
        "text": "Resposta gerada pela IA.",
        "input_tokens": 10,
        "output_tokens": 20,
        "total_tokens": 30,
    }

    service.gerar_resposta.assert_called_once_with(
        prompt="Explique o que é Python.",
        max_tokens=500,
        temperature=0.7,
    )


def test_gerar_resposta_com_prompt_vazio():
    service = MagicMock()

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/gerar-resposta",
        json={
            "prompt": "",
            "max_tokens": 500,
            "temperature": 0.7,
        },
    )

    assert resposta.status_code == 422

    service.gerar_resposta.assert_not_called()


def test_conversar_com_historico_com_sucesso():
    service = MagicMock()

    service.conversar.return_value = {
        "text": "Você está estudando Python.",
        "input_tokens": 30,
        "output_tokens": 12,
        "total_tokens": 42,
    }

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/conversar",
        json={
            "messages": [
                {
                    "role": "user",
                    "content": "Estou estudando Python.",
                },
                {
                    "role": "model",
                    "content": "Que legal!",
                },
                {
                    "role": "user",
                    "content": "O que estou estudando?",
                },
            ],
            "max_tokens": 500,
            "temperature": 0.5,
        },
    )

    assert resposta.status_code == 200

    assert resposta.json() == {
        "text": "Você está estudando Python.",
        "input_tokens": 30,
        "output_tokens": 12,
        "total_tokens": 42,
    }

    service.conversar.assert_called_once_with(
        messages=[
            LLMMessage(
                role="user",
                content="Estou estudando Python.",
            ),
            LLMMessage(
                role="model",
                content="Que legal!",
            ),
            LLMMessage(
                role="user",
                content="O que estou estudando?",
            ),
        ],
        max_tokens=500,
        temperature=0.5,
    )


def test_conversar_com_historico_vazio():
    service = MagicMock()

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/conversar",
        json={
            "messages": [],
        },
    )

    assert resposta.status_code == 422

    service.conversar.assert_not_called()


def test_conversar_com_papel_invalido():
    service = MagicMock()

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/conversar",
        json={
            "messages": [
                {
                    "role": "admin",
                    "content": "Mensagem inválida.",
                }
            ],
        },
    )

    assert resposta.status_code == 422

    service.conversar.assert_not_called()


def test_conversar_com_conteudo_vazio():
    service = MagicMock()

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/conversar",
        json={
            "messages": [
                {
                    "role": "user",
                    "content": "",
                }
            ],
        },
    )

    assert resposta.status_code == 422

    service.conversar.assert_not_called()


def test_gerar_json_com_sucesso():
    service = MagicMock()

    service.gerar_json.return_value = (
        AnaliseProfissional(
            nome="Caio",
            linguagem="Python",
            nivel="intermediario",
        ),
        LLMResponse(
            text='{"nome": "Caio", "linguagem": "Python", "nivel": "intermediario"}',
            input_tokens=20,
            output_tokens=15,
            total_tokens=35,
        ),
    )

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/gerar-json",
        json={
            "prompt": "Analise o profissional e retorne JSON.",
            "max_tokens": 500,
            "temperature": 0.0,
        },
    )

    assert resposta.status_code == 200

    assert resposta.json() == {
        "analise": {
            "nome": "Caio",
            "linguagem": "Python",
            "nivel": "intermediario",
        },
        "input_tokens": 20,
        "output_tokens": 15,
        "total_tokens": 35,
    }

    service.gerar_json.assert_called_once_with(
        prompt="Analise o profissional e retorne JSON.",
        max_tokens=500,
        temperature=0.0,
    )


def test_gerar_json_com_prompt_vazio():
    service = MagicMock()

    client = criar_cliente_teste(service)

    resposta = client.post(
        "/ia/gerar-json",
        json={
            "prompt": "",
            "max_tokens": 500,
            "temperature": 0.0,
        },
    )

    assert resposta.status_code == 422

    service.gerar_json.assert_not_called()
