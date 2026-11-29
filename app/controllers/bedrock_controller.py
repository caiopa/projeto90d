from collections.abc import Callable

from fastapi import APIRouter

from app.schemas.bedrock_schema import (
    BedrockRequest,
    BedrockResponse,
)
from app.services.bedrock_service import BedrockService


def criar_bedrock_controller(
    service_provider: Callable[[], BedrockService],
) -> APIRouter:

    router = APIRouter()

    @router.post(
        "/ia/gerar-resposta",
        response_model=BedrockResponse,
    )
    def gerar_resposta(dados: BedrockRequest):
        service = service_provider()

        return service.gerar_resposta(
            prompt=dados.prompt,
            max_tokens=dados.max_tokens,
            temperature=dados.temperature,
        )

    return router
