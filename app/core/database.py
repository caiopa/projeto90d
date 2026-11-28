import sqlite3

DATABASE_PATH = "itens.db"


def conectar_banco(database_path: str = DATABASE_PATH):
    conexao = sqlite3.connect(database_path)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabelas(database_path: str = DATABASE_PATH):
    with conectar_banco(database_path) as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS itens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                quantidade INTEGER NOT NULL
            )
        """)
