from fastapi import APIRouter, Depends

from app.core.dependencies import criar_llm_service
from app.schemas.llm_schema import LLMRequest, LLMResponseSchema
from app.services.llm_service import LLMService


def criar_llm_controller() -> APIRouter:

    router = APIRouter()

    @router.post(
        "/ia/gerar-resposta",
        response_model=LLMResponseSchema,
    )
    def gerar_resposta(
        dados: LLMRequest,
        service: LLMService = Depends(criar_llm_service),
    ):
        return service.gerar_resposta(
            prompt=dados.prompt,
            max_tokens=dados.max_tokens,
            temperature=dados.temperature,
        )

    return router