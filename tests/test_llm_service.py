from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMMessage, LLMResponse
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


def test_deve_conversar_com_historico_com_sucesso():
    provider = MagicMock()

    provider.chat.return_value = LLMResponse(
        text="Você está estudando Python.",
        input_tokens=30,
        output_tokens=12,
        total_tokens=42,
    )

    service = LLMService(provider)

    mensagens = [
        LLMMessage(role="user", content="Estou estudando Python."),
        LLMMessage(role="model", content="Que legal!"),
        LLMMessage(role="user", content="O que estou estudando?"),
    ]

    resultado = service.conversar(messages=mensagens)

    assert resultado.text == "Você está estudando Python."
    assert resultado.input_tokens == 30
    assert resultado.output_tokens == 12
    assert resultado.total_tokens == 42

    provider.chat.assert_called_once_with(
        messages=mensagens,
        max_tokens=1000,
        temperature=0.0,
    )


def test_nao_deve_aceitar_historico_vazio():
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.conversar(messages=[])

    assert erro.value.code == "EMPTY_CHAT_HISTORY"
    assert erro.value.status_code == 400

    provider.chat.assert_not_called()


def test_nao_deve_aceitar_papel_de_mensagem_invalido():
    provider = MagicMock()
    service = LLMService(provider)

    mensagens = [
        LLMMessage(role="admin", content="Mensagem inválida"),
    ]

    with pytest.raises(AppException) as erro:
        service.conversar(messages=mensagens)

    assert erro.value.code == "INVALID_MESSAGE_ROLE"
    assert erro.value.status_code == 400

    provider.chat.assert_not_called()


def test_nao_deve_aceitar_conteudo_vazio_no_historico():
    provider = MagicMock()
    service = LLMService(provider)

    mensagens = [
        LLMMessage(role="user", content="   "),
    ]

    with pytest.raises(AppException) as erro:
        service.conversar(messages=mensagens)

    assert erro.value.code == "INVALID_MESSAGE_CONTENT"
    assert erro.value.status_code == 400

    provider.chat.assert_not_called()


def test_nao_deve_aceitar_quantidade_de_tokens_invalida_no_chat():
    provider = MagicMock()
    service = LLMService(provider)

    mensagens = [
        LLMMessage(role="user", content="Olá"),
    ]

    with pytest.raises(AppException) as erro:
        service.conversar(
            messages=mensagens,
            max_tokens=0,
        )

    assert erro.value.code == "INVALID_MAX_TOKENS"
    assert erro.value.status_code == 400

    provider.chat.assert_not_called()


@pytest.mark.parametrize("temperature", [-0.1, 1.1])
def test_nao_deve_aceitar_temperatura_invalida_no_chat(temperature):
    provider = MagicMock()
    service = LLMService(provider)

    mensagens = [
        LLMMessage(role="user", content="Olá"),
    ]

    with pytest.raises(AppException) as erro:
        service.conversar(
            messages=mensagens,
            temperature=temperature,
        )

    assert erro.value.code == "INVALID_TEMPERATURE"
    assert erro.value.status_code == 400

    provider.chat.assert_not_called()


def test_deve_gerar_json_com_sucesso():
    provider = MagicMock()

    provider.generate.return_value = LLMResponse(
        text='{"nome": "Caio", "linguagem": "Python", "nivel": "intermediario"}',
        input_tokens=20,
        output_tokens=15,
        total_tokens=35,
    )

    service = LLMService(provider)

    analise, resposta = service.gerar_json(
        prompt="Analise o profissional e retorne JSON."
    )

    assert analise.nome == "Caio"
    assert analise.linguagem == "Python"
    assert analise.nivel == "intermediario"
    assert resposta.total_tokens == 35

    provider.generate.assert_called_once()


def test_nao_deve_aceitar_json_malformado():
    provider = MagicMock()

    provider.generate.return_value = LLMResponse(
        text='{"nome": "Caio"',
        input_tokens=10,
        output_tokens=5,
        total_tokens=15,
    )

    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_json(prompt="Gere um JSON.")

    assert erro.value.code == "INVALID_LLM_JSON"
    assert erro.value.status_code == 502


def test_nao_deve_aceitar_json_com_estrutura_invalida():
    provider = MagicMock()

    provider.generate.return_value = LLMResponse(
        text='{"nome": "Caio", "linguagem": "Python"}',
        input_tokens=10,
        output_tokens=5,
        total_tokens=15,
    )

    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_json(prompt="Gere um JSON.")

    assert erro.value.code == "INVALID_LLM_JSON_SCHEMA"
    assert erro.value.status_code == 502


def test_nao_deve_gerar_json_com_prompt_vazio():
    provider = MagicMock()
    service = LLMService(provider)

    with pytest.raises(AppException) as erro:
        service.gerar_json(prompt="")

    assert erro.value.code == "INVALID_PROMPT"
    assert erro.value.status_code == 400

    provider.generate.assert_not_called()
