import json

from pydantic import ValidationError

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMMessage, LLMProvider, LLMResponse
from app.schemas.llm_schema import AnaliseProfissional


class LLMService:

    def __init__(self, provider: LLMProvider):
        self.provider = provider

    def gerar_resposta(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.0,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise AppException(
                message="O prompt não pode estar vazio.",
                code="INVALID_PROMPT",
                status_code=400,
            )

        if max_tokens <= 0:
            raise AppException(
                message="A quantidade de tokens deve ser maior que zero.",
                code="INVALID_MAX_TOKENS",
                status_code=400,
            )

        if not 0 <= temperature <= 1:
            raise AppException(
                message="A temperatura deve estar entre 0 e 1.",
                code="INVALID_TEMPERATURE",
                status_code=400,
            )

        return self.provider.generate(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    def gerar_json(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.0,
    ) -> tuple[AnaliseProfissional, LLMResponse]:

        resposta = self.gerar_resposta(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        try:
            dados_json = json.loads(resposta.text)

        except json.JSONDecodeError as erro:
            raise AppException(
                message="A IA retornou um JSON inválido.",
                code="INVALID_LLM_JSON",
                status_code=502,
            ) from erro

        try:
            analise = AnaliseProfissional.model_validate(dados_json)

        except ValidationError as erro:
            raise AppException(
                message="A IA retornou um JSON com estrutura inválida.",
                code="INVALID_LLM_JSON_SCHEMA",
                status_code=502,
            ) from erro

        return analise, resposta

    def conversar(
        self,
        messages: list[LLMMessage],
        max_tokens: int = 1000,
        temperature: float = 0.0,
    ) -> LLMResponse:

        if not messages:
            raise AppException(
                message="O histórico da conversa não pode estar vazio.",
                code="EMPTY_CHAT_HISTORY",
                status_code=400,
            )

        if max_tokens <= 0:
            raise AppException(
                message="A quantidade de tokens deve ser maior que zero.",
                code="INVALID_MAX_TOKENS",
                status_code=400,
            )

        if not 0 <= temperature <= 1:
            raise AppException(
                message="A temperatura deve estar entre 0 e 1.",
                code="INVALID_TEMPERATURE",
                status_code=400,
            )

        for mensagem in messages:
            if mensagem.role not in ("user", "model"):
                raise AppException(
                    message="O papel da mensagem deve ser user ou model.",
                    code="INVALID_MESSAGE_ROLE",
                    status_code=400,
                )

            if not mensagem.content or not mensagem.content.strip():
                raise AppException(
                    message="O conteúdo das mensagens não pode estar vazio.",
                    code="INVALID_MESSAGE_CONTENT",
                    status_code=400,
                )

        return self.provider.chat(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
