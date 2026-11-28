from pydantic import BaseModel


class Item(BaseModel):
    nome: str
    quantidade: int
