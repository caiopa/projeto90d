from app.core.exceptions import AppException
from app.repositories.bedrock_repository import BedrockRepository


class BedrockService:

    def __init__(self, repository: BedrockRepository):
        self.repository = repository

    def gerar_resposta(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.7,
    ) -> dict:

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

        return self.repository.gerar_resposta(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )
