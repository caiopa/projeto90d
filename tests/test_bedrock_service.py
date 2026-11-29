from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AppException
from app.services.bedrock_service import BedrockService


def test_deve_gerar_resposta_com_sucesso():
    repository = MagicMock()

    repository.gerar_resposta.return_value = {
        "texto": "Resposta gerada",
        "tokens_entrada": 10,
        "tokens_saida": 15,
        "tokens_total": 25,
    }

    service = BedrockService(repository)

    resultado = service.gerar_resposta(prompt="Explique Python")

    assert resultado["texto"] == "Resposta gerada"
    assert resultado["tokens_total"] == 25

    repository.gerar_resposta.assert_called_once_with(
        prompt="Explique Python",
        max_tokens=500,
        temperature=0.7,
    )


def test_nao_deve_aceitar_prompt_vazio():
    repository = MagicMock()
    service = BedrockService(repository)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(prompt="")

    assert erro.value.code == "INVALID_PROMPT"
    assert erro.value.status_code == 400

    repository.gerar_resposta.assert_not_called()


def test_nao_deve_aceitar_prompt_com_espacos():
    repository = MagicMock()
    service = BedrockService(repository)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(prompt="   ")

    assert erro.value.code == "INVALID_PROMPT"

    repository.gerar_resposta.assert_not_called()


def test_nao_deve_aceitar_quantidade_de_tokens_invalida():
    repository = MagicMock()
    service = BedrockService(repository)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(
            prompt="Olá",
            max_tokens=0,
        )

    assert erro.value.code == "INVALID_MAX_TOKENS"
    assert erro.value.status_code == 400

    repository.gerar_resposta.assert_not_called()


@pytest.mark.parametrize("temperature", [-0.1, 1.1])
def test_nao_deve_aceitar_temperatura_invalida(temperature):
    repository = MagicMock()
    service = BedrockService(repository)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(
            prompt="Olá",
            temperature=temperature,
        )

    assert erro.value.code == "INVALID_TEMPERATURE"
    assert erro.value.status_code == 400

    repository.gerar_resposta.assert_not_called()
