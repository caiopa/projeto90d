from app.core.database import conectar_banco, DATABASE_PATH
from app.schemas.item import Item


class ItemRepository:
    def __init__(self, database_path: str = DATABASE_PATH):
        self.database_path = database_path

    def listar(self) -> list[dict]:
        with conectar_banco(self.database_path) as conexao:
            itens = conexao.execute("SELECT * FROM itens").fetchall()

            return [dict(item) for item in itens]

    def criar(self, item: Item) -> dict:
        with conectar_banco(self.database_path) as conexao:
            cursor = conexao.execute(
                """
                INSERT INTO itens (nome, quantidade)
                VALUES (?, ?)
                """,
                (item.nome, item.quantidade),
            )

            novo_item = conexao.execute(
                "SELECT * FROM itens WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

            return dict(novo_item)

    def consultar_por_id(self, item_id: int) -> dict | None:
        with conectar_banco(self.database_path) as conexao:
            item = conexao.execute(
                "SELECT * FROM itens WHERE id = ?",
                (item_id,),
            ).fetchone()

            if item is None:
                return None

            return dict(item)
