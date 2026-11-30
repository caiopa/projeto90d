from app.core.aws import criar_cliente_bedrock
from app.core.config import settings
from app.core.exceptions import AppException
from app.repositories.llm.bedrock_provider import BedrockProvider
from app.repositories.llm.gemini_provider import GeminiProvider
from app.services.llm_service import LLMService


def criar_llm_service() -> LLMService:

    provider = settings.llm_provider.lower()

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise AppException(
                message="A chave da API Gemini não está configurada.",
                code="LLM_NOT_CONFIGURED",
                status_code=503,
            )

        llm_provider = GeminiProvider(
            api_key=settings.gemini_api_key,
            model=settings.gemini_model,
        )

    elif provider == "bedrock":
        if not settings.bedrock_model_id:
            raise AppException(
                message="O modelo Bedrock não está configurado.",
                code="LLM_NOT_CONFIGURED",
                status_code=503,
            )

        llm_provider = BedrockProvider(
            bedrock_client=criar_cliente_bedrock(),
            model_id=settings.bedrock_model_id,
        )

    else:
        raise AppException(
            message="O provedor LLM configurado não é válido.",
            code="INVALID_LLM_PROVIDER",
            status_code=503,
        )

    return LLMService(llm_provider)
