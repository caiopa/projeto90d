
from botocore.exceptions import ClientError

from app.core.exceptions import AppException
from app.repositories.llm.base import LLMMessage, LLMResponse


class BedrockProvider:

    def __init__(self, bedrock_client, model_id: str):
        self.bedrock_client = bedrock_client
        self.model_id = model_id

    def generate(
        self,
        prompt: str,
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        try:
            resposta = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": prompt}],
                    }
                ],
                inferenceConfig={
                    "maxTokens": max_tokens,
                    "temperature": temperature,
                },
            )

            texto = "".join(
                bloco["text"]
                for bloco in resposta["output"]["message"]["content"]
                if "text" in bloco
            )

            uso = resposta.get("usage", {})

            return LLMResponse(
                text=texto,
                input_tokens=uso.get("inputTokens", 0),
                output_tokens=uso.get("outputTokens", 0),
                total_tokens=uso.get("totalTokens", 0),
            )

        except ClientError as erro:
            raise AppException(
                message="Não foi possível gerar uma resposta com o provedor LLM.",
                code="LLM_GENERATION_ERROR",
                status_code=502,
            ) from erro

    def chat(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.0,
        max_tokens: int = 1000,
    ) -> LLMResponse:
        try:
            historico = [
                {
                    "role": "assistant" if mensagem.role == "model" else "user",
                    "content": [{"text": mensagem.content}],
                }
                for mensagem in messages
            ]

            resposta = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=historico,
                inferenceConfig={
                    "maxTokens": max_tokens,
                    "temperature": temperature,
                },
            )

            texto = "".join(
                bloco["text"]
                for bloco in resposta["output"]["message"]["content"]
                if "text" in bloco
            )

            uso = resposta.get("usage", {})

            return LLMResponse(
                text=texto,
                input_tokens=uso.get("inputTokens", 0),
                output_tokens=uso.get("outputTokens", 0),
                total_tokens=uso.get("totalTokens", 0),
            )

        except ClientError as erro:
            raise AppException(
                message="Não foi possível gerar uma resposta com o provedor LLM.",
                code="LLM_GENERATION_ERROR",
                status_code=502,
            ) from erro
