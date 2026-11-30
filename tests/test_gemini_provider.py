
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from google.genai.errors import APIError

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMResponse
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
        erro.value.message
        == "Não foi possível gerar uma resposta com o provedor LLM."
    )
