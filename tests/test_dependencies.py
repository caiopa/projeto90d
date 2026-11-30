
from unittest.mock import MagicMock

import pytest

import app.core.dependencies as dependencies
from app.core.exceptions import AppException
from app.repositories.llm.bedrock_provider import BedrockProvider
from app.repositories.llm.gemini_provider import GeminiProvider
from app.services.llm_service import LLMService


def test_deve_criar_service_com_gemini(monkeypatch):
    provider = MagicMock()
    criar_provider = MagicMock(return_value=provider)

    monkeypatch.setattr(dependencies.settings, "llm_provider", "gemini")
    monkeypatch.setattr(dependencies.settings, "gemini_api_key", "chave-teste")
    monkeypatch.setattr(dependencies, "GeminiProvider", criar_provider)

    service = dependencies.criar_llm_service()

    assert isinstance(service, LLMService)
    assert service.provider is provider

    criar_provider.assert_called_once_with(
        api_key="chave-teste",
        model=dependencies.settings.gemini_model,
    )


def test_deve_criar_service_com_bedrock(monkeypatch):
    provider = MagicMock()
    criar_provider = MagicMock(return_value=provider)
    cliente = MagicMock()

    monkeypatch.setattr(dependencies.settings, "llm_provider", "bedrock")
    monkeypatch.setattr(dependencies.settings, "bedrock_model_id", "modelo-teste")
    monkeypatch.setattr(dependencies, "criar_cliente_bedrock", lambda: cliente)
    monkeypatch.setattr(dependencies, "BedrockProvider", criar_provider)

    service = dependencies.criar_llm_service()

    assert isinstance(service, LLMService)
    assert service.provider is provider

    criar_provider.assert_called_once_with(
        bedrock_client=cliente,
        model_id="modelo-teste",
    )


def test_deve_lancar_erro_quando_chave_gemini_nao_estiver_configurada(
    monkeypatch,
):
    monkeypatch.setattr(dependencies.settings, "llm_provider", "gemini")
    monkeypatch.setattr(dependencies.settings, "gemini_api_key", "")

    with pytest.raises(AppException) as erro:
        dependencies.criar_llm_service()

    assert erro.value.status_code == 503
    assert erro.value.code == "LLM_NOT_CONFIGURED"


def test_deve_lancar_erro_quando_modelo_bedrock_nao_estiver_configurado(
    monkeypatch,
):
    monkeypatch.setattr(dependencies.settings, "llm_provider", "bedrock")
    monkeypatch.setattr(dependencies.settings, "bedrock_model_id", "")

    with pytest.raises(AppException) as erro:
        dependencies.criar_llm_service()

    assert erro.value.status_code == 503
    assert erro.value.code == "LLM_NOT_CONFIGURED"


def test_deve_lancar_erro_quando_provedor_for_invalido(monkeypatch):
    monkeypatch.setattr(dependencies.settings, "llm_provider", "provedor-invalido")

    with pytest.raises(AppException) as erro:
        dependencies.criar_llm_service()

    assert erro.value.status_code == 503
    assert erro.value.code == "INVALID_LLM_PROVIDER"
