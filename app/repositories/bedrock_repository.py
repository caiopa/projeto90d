from botocore.exceptions import ClientError

from app.core.exceptions import AppException


class BedrockRepository:

    def __init__(self, bedrock_client, model_id: str):
        self.bedrock_client = bedrock_client
        self.model_id = model_id

    def gerar_resposta(
        self,
        prompt: str,
        max_tokens: int = 500,
        temperature: float = 0.7,
    ) -> dict:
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

            return {
                "texto": texto,
                "tokens_entrada": uso.get("inputTokens", 0),
                "tokens_saida": uso.get("outputTokens", 0),
                "tokens_total": uso.get("totalTokens", 0),
            }

        except ClientError as erro:

            raise AppException(
                message="Não foi possível gerar uma resposta com o Bedrock.",
                code="BEDROCK_GENERATION_ERROR",
                status_code=502,
            ) from erro
