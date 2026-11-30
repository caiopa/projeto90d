
from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.controllers.llm_controller import criar_llm_controller
from app.core.dependencies import criar_llm_service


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
