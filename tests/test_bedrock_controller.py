from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.controllers.bedrock_controller import criar_bedrock_controller


def criar_cliente_teste(service_provider):
    app = FastAPI()

    app.include_router(criar_bedrock_controller(service_provider))

    return TestClient(app)


def test_gerar_resposta_com_sucesso():
    service = MagicMock()

    service.gerar_resposta.return_value = {
        "texto": "Resposta gerada pela IA.",
        "tokens_entrada": 10,
        "tokens_saida": 20,
        "tokens_total": 30,
    }

    service_provider = MagicMock(return_value=service)

    client = criar_cliente_teste(service_provider)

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
        "texto": "Resposta gerada pela IA.",
        "tokens_entrada": 10,
        "tokens_saida": 20,
        "tokens_total": 30,
    }

    service_provider.assert_called_once()

    service.gerar_resposta.assert_called_once_with(
        prompt="Explique o que é Python.",
        max_tokens=500,
        temperature=0.7,
    )


def test_gerar_resposta_com_prompt_vazio():
    service_provider = MagicMock()

    client = criar_cliente_teste(service_provider)

    resposta = client.post(
        "/ia/gerar-resposta",
        json={
            "prompt": "",
            "max_tokens": 500,
            "temperature": 0.7,
        },
    )

    assert resposta.status_code == 422

    service_provider.assert_not_called()
