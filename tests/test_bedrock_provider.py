
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from app.core.exceptions import AppException
from app.repositories.llm.bedrock_provider import BedrockProvider


def test_deve_gerar_resposta_com_sucesso():
    bedrock_client = MagicMock()

    bedrock_client.converse.return_value = {
        "output": {
            "message": {
                "role": "assistant",
                "content": [{"text": "Olá! Como posso ajudar?"}],
            }
        },
        "usage": {
            "inputTokens": 12,
            "outputTokens": 8,
            "totalTokens": 20,
        },
    }

    provider = BedrockProvider(
        bedrock_client=bedrock_client,
        model_id="modelo-teste",
    )

    resultado = provider.generate(prompt="Olá, tudo bem?")

    assert resultado.text == "Olá! Como posso ajudar?"
    assert resultado.input_tokens == 12
    assert resultado.output_tokens == 8
    assert resultado.total_tokens == 20


def test_deve_enviar_parametros_corretos_para_o_bedrock():
    bedrock_client = MagicMock()

    bedrock_client.converse.return_value = {
        "output": {"message": {"content": [{"text": "Resposta"}]}},
        "usage": {
            "inputTokens": 5,
            "outputTokens": 5,
            "totalTokens": 10,
        },
    }

    provider = BedrockProvider(
        bedrock_client=bedrock_client,
        model_id="modelo-teste",
    )

    provider.generate(
        prompt="Explique Python",
        max_tokens=300,
        temperature=0.5,
    )

    bedrock_client.converse.assert_called_once_with(
        modelId="modelo-teste",
        messages=[
            {
                "role": "user",
                "content": [{"text": "Explique Python"}],
            }
        ],
        inferenceConfig={
            "maxTokens": 300,
            "temperature": 0.5,
        },
    )


def test_deve_lancar_app_exception_quando_bedrock_falhar():
    bedrock_client = MagicMock()

    bedrock_client.converse.side_effect = ClientError(
        error_response={
            "Error": {
                "Code": "AccessDeniedException",
                "Message": "Acesso negado",
            }
        },
        operation_name="Converse",
    )

    provider = BedrockProvider(
        bedrock_client=bedrock_client,
        model_id="modelo-teste",
    )

    with pytest.raises(AppException) as erro:
        provider.generate(prompt="Olá")

    assert erro.value.code == "LLM_GENERATION_ERROR"
    assert erro.value.status_code == 502
    assert (
        erro.value.message
        == "Não foi possível gerar uma resposta com o provedor LLM."
    )


def test_deve_retornar_zero_quando_uso_de_tokens_nao_estiver_disponivel():
    bedrock_client = MagicMock()

    bedrock_client.converse.return_value = {
        "output": {
            "message": {
                "content": [{"text": "Resposta sem dados de uso"}]
            }
        }
    }

    provider = BedrockProvider(
        bedrock_client=bedrock_client,
        model_id="modelo-teste",
    )

    resultado = provider.generate(prompt="Olá")

    assert resultado.text == "Resposta sem dados de uso"
    assert resultado.input_tokens == 0
    assert resultado.output_tokens == 0
    assert resultado.total_tokens == 0
