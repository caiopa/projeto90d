from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from google.genai.errors import APIError

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMMessage, LLMResponse
from app.repositories.llm.gemini_provider import GeminiProvider


def criar_provider_teste():
    provider = GeminiProvider(
        api_key="chave-teste",
        model="modelo-teste",
    )

    provider.client = MagicMock()

    return provider


def test_deve_gerar_resposta_com_sucesso():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Resposta gerada pelo Gemini.",
        usage_metadata=SimpleNamespace(
            prompt_token_count=10,
            candidates_token_count=20,
            total_token_count=30,
        ),
    )

    resposta = provider.generate(
        prompt="Explique Python.",
        temperature=0.7,
        max_tokens=500,
    )

    assert isinstance(resposta, LLMResponse)
    assert resposta.text == "Resposta gerada pelo Gemini."
    assert resposta.input_tokens == 10
    assert resposta.output_tokens == 20
    assert resposta.total_tokens == 30


def test_deve_enviar_parametros_corretos_para_o_gemini():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Resposta.",
        usage_metadata=None,
    )

    provider.generate(
        prompt="Explique Python.",
        temperature=0.5,
        max_tokens=300,
    )

    chamada = provider.client.models.generate_content.call_args

    assert chamada.kwargs["model"] == "modelo-teste"
    assert chamada.kwargs["contents"] == "Explique Python."
    assert chamada.kwargs["config"].temperature == 0.5
    assert chamada.kwargs["config"].max_output_tokens == 300


def test_deve_retornar_zero_quando_uso_de_tokens_nao_estiver_disponivel():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Resposta sem metadados.",
        usage_metadata=None,
    )

    resposta = provider.generate("Explique Python.")

    assert resposta.input_tokens == 0
    assert resposta.output_tokens == 0
    assert resposta.total_tokens == 0


def test_deve_lancar_app_exception_quando_gemini_falhar():
    provider = criar_provider_teste()

    provider.client.models.generate_content.side_effect = APIError(
        500,
        {"error": {"message": "Erro simulado"}},
    )

    with pytest.raises(AppException) as erro:
        provider.generate("Explique Python.")

    assert erro.value.status_code == 502
    assert erro.value.code == "LLM_GENERATION_ERROR"
    assert (
        erro.value.message == "Não foi possível gerar uma resposta com o provedor LLM."
    )


def test_deve_conversar_com_historico_com_sucesso():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Você está estudando Python.",
        usage_metadata=SimpleNamespace(
            prompt_token_count=30,
            candidates_token_count=12,
            total_token_count=42,
        ),
    )

    mensagens = [
        LLMMessage(role="user", content="Estou estudando Python."),
        LLMMessage(role="model", content="Que legal!"),
        LLMMessage(role="user", content="O que estou estudando?"),
    ]

    resposta = provider.chat(messages=mensagens)

    assert resposta.text == "Você está estudando Python."
    assert resposta.input_tokens == 30
    assert resposta.output_tokens == 12
    assert resposta.total_tokens == 42

    provider.client.models.generate_content.assert_called_once()


def test_deve_enviar_historico_e_parametros_corretamente_para_o_gemini():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Resposta.",
        usage_metadata=None,
    )

    mensagens = [
        LLMMessage(role="user", content="Olá."),
        LLMMessage(role="model", content="Olá! Como posso ajudar?"),
    ]

    provider.chat(
        messages=mensagens,
        temperature=0.7,
        max_tokens=500,
    )

    chamada = provider.client.models.generate_content.call_args

    assert chamada.kwargs["model"] == "modelo-teste"
    assert len(chamada.kwargs["contents"]) == 2
    assert chamada.kwargs["contents"][0].role == "user"
    assert chamada.kwargs["contents"][1].role == "model"
    assert chamada.kwargs["config"].temperature == 0.7
    assert chamada.kwargs["config"].max_output_tokens == 500


def test_chat_deve_retornar_zero_quando_uso_de_tokens_nao_estiver_disponivel():
    provider = criar_provider_teste()

    provider.client.models.generate_content.return_value = SimpleNamespace(
        text="Resposta sem metadados.",
        usage_metadata=None,
    )

    mensagens = [
        LLMMessage(role="user", content="Olá."),
    ]

    resposta = provider.chat(messages=mensagens)

    assert resposta.input_tokens == 0
    assert resposta.output_tokens == 0
    assert resposta.total_tokens == 0


def test_deve_lancar_app_exception_quando_chat_gemini_falhar():
    provider = criar_provider_teste()

    provider.client.models.generate_content.side_effect = APIError(
        500,
        {"error": {"message": "Erro simulado"}},
    )

    mensagens = [
        LLMMessage(role="user", content="Olá."),
    ]

    with pytest.raises(AppException) as erro:
        provider.chat(messages=mensagens)

    assert erro.value.status_code == 502
    assert erro.value.code == "LLM_GENERATION_ERROR"
