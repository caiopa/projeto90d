from fastapi import APIRouter, Depends

from app.core.dependencies import criar_llm_service
from app.repositories.llm.base import LLMMessage
from app.schemas.llm_schema import (
    AnaliseProfissional,
    ChatRequest,
    ChatResponse,
    GerarJSONResponse,
    LLMRequest,
    LLMResponseSchema,
)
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

    @router.post(
        "/ia/conversar",
        response_model=ChatResponse,
    )
    def conversar(
        dados: ChatRequest,
        service: LLMService = Depends(criar_llm_service),
    ):
        messages = [
            LLMMessage(
                role=mensagem.role,
                content=mensagem.content,
            )
            for mensagem in dados.messages
        ]

        return service.conversar(
            messages=messages,
            max_tokens=dados.max_tokens,
            temperature=dados.temperature,
        )

    @router.post(
        "/ia/gerar-json",
        response_model=GerarJSONResponse,
    )
    def gerar_json(
        dados: LLMRequest,
        service: LLMService = Depends(criar_llm_service),
    ):
        analise, resposta = service.gerar_json(
            prompt=dados.prompt,
            max_tokens=dados.max_tokens,
            temperature=dados.temperature,
        )

        return GerarJSONResponse(
            analise=analise,
            input_tokens=resposta.input_tokens,
            output_tokens=resposta.output_tokens,
            total_tokens=resposta.total_tokens,
        )

    return router
