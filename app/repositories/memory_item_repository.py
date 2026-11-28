class MemoryItemRepository:
    def __init__(self):
        self.itens = []
        self.proximo_id = 1

    def listar(self) -> list[dict]:
        return self.itens.copy()

    def criar(self, item) -> dict:
        novo_item = {
            "id": self.proximo_id,
            "nome": item.nome,
            "quantidade": item.quantidade,
        }

        self.itens.append(novo_item)
        self.proximo_id += 1

        return novo_item.copy()
