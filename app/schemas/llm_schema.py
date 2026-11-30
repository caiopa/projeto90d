from typing import Literal

from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    prompt: str = Field(min_length=1)
    max_tokens: int = Field(default=1000, gt=0)
    temperature: float = Field(default=0.0, ge=0, le=1)


class LLMResponseSchema(BaseModel):
    text: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


class ChatMessageSchema(BaseModel):
    role: Literal["user", "model"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    messages: list[ChatMessageSchema] = Field(min_length=1)
    max_tokens: int = Field(default=1000, gt=0)
    temperature: float = Field(default=0.0, ge=0, le=1)


class ChatResponse(BaseModel):
    text: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


class AnaliseProfissional(BaseModel):
    nome: str
    linguagem: str
    nivel: str


class GerarJSONResponse(BaseModel):
    analise: AnaliseProfissional
    input_tokens: int
    output_tokens: int
    total_tokens: int
