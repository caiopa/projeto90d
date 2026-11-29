from pydantic import BaseModel, Field


class BedrockRequest(BaseModel):
    prompt: str = Field(min_length=1)
    max_tokens: int = Field(default=500, gt=0)
    temperature: float = Field(default=0.7, ge=0, le=1)


class BedrockResponse(BaseModel):
    texto: str
    tokens_entrada: int
    tokens_saida: int
    tokens_total: int
