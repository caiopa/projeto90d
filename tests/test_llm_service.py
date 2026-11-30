
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMResponse
from app.services.llm_service import LLMService


def test_deve_gerar_resposta_com_sucesso():
    provider = MagicMock()

    provider.generate.return_value = LLMResponse(
        text="Resposta gerada",
        input_tokens=10,
        output_tokens=15,
        total_tokens=25,
    )

    service = LLMService(provider)

    resultado = service.gerar_resposta(prompt="Explique Python")

    assert resultado.text == "Resposta gerada"
    assert resultado.total_tokens == 25

    provider.generate.assert_called_once_with(
        prompt="Explique Python",
        max_tokens=1000,
        temperature=0.0,
    )


def test_nao_deve_aceitar_prompt_vazio():
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(prompt="")

    assert erro.value.code == "INVALID_PROMPT"
    assert erro.value.status_code == 400

    provider.generate.assert_not_called()


def test_nao_deve_aceitar_prompt_com_espacos():
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(prompt="   ")

    assert erro.value.code == "INVALID_PROMPT"

    provider.generate.assert_not_called()


def test_nao_deve_aceitar_quantidade_de_tokens_invalida():
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(
            prompt="Olá",
            max_tokens=0,
        )

    assert erro.value.code == "INVALID_MAX_TOKENS"
    assert erro.value.status_code == 400

    provider.generate.assert_not_called()


@pytest.mark.parametrize("temperature", [-0.1, 1.1])
def test_nao_deve_aceitar_temperatura_invalida(temperature):
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_resposta(
            prompt="Olá",
            temperature=temperature,
        )

    assert erro.value.code == "INVALID_TEMPERATURE"
    assert erro.value.status_code == 400

    provider.generate.assert_not_called()
