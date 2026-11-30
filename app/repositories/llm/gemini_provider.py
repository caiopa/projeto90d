
from google import genai
from google.genai import types
from google.genai.errors import APIError

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMMessage, LLMResponse


class GeminiProvider:

    def __init__(self, api_key: str, model: str):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate(
        self,
        prompt: str,
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )

        except APIError as erro:
            raise AppException(
                message="Não foi possível gerar uma resposta com o provedor LLM.",
                code="LLM_GENERATION_ERROR",
                status_code=502,
            ) from erro

        usage = response.usage_metadata

        return LLMResponse(
            text=response.text or "",
            input_tokens=usage.prompt_token_count if usage else 0,
            output_tokens=usage.candidates_token_count if usage else 0,
            total_tokens=usage.total_token_count if usage else 0,
        )

    def chat(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        try:
            historico = [
                types.Content(
                    role=mensagem.role,
                    parts=[types.Part.from_text(text=mensagem.content)],
                )
                for mensagem in messages
            ]

            response = self.client.models.generate_content(
                model=self.model,
                contents=historico,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )

        except APIError as erro:
            raise AppException(
                message="Não foi possível gerar uma resposta com o provedor LLM.",
                code="LLM_GENERATION_ERROR",
                status_code=502,
            ) from erro

        usage = response.usage_metadata

        return LLMResponse(
            text=response.text or "",
            input_tokens=usage.prompt_token_count if usage else 0,
            output_tokens=usage.candidates_token_count if usage else 0,
            total_tokens=usage.total_token_count if usage else 0,
        )
