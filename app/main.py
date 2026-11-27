from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title="Minha API de Itens")


# Modelo dos dados recebidos
class Item(BaseModel):
    nome: str
    quantidade: int


# Conexão com o banco de dados
def conectar_banco():
    conexao = sqlite3.connect("itens.db")
    conexao.row_factory = sqlite3.Row
    return conexao


# Criar tabela automaticamente
def criar_tabela():
    conexao = conectar_banco()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()


criar_tabela()


# GET: listar todos os itens
@app.get("/itens")
def listar_itens():
    conexao = conectar_banco()

    itens = conexao.execute("SELECT * FROM itens").fetchall()

    conexao.close()

    return [dict(item) for item in itens]


# POST: cadastrar um item
@app.post("/itens", status_code=201)
def cadastrar_item(item: Item):

    if item.quantidade <= 0:
        raise HTTPException(
            status_code=400, detail="A quantidade deve ser maior que zero."
        )

    conexao = conectar_banco()

    cursor = conexao.execute(
        "INSERT INTO itens (nome, quantidade) VALUES (?, ?)",
        (item.nome, item.quantidade),
    )

    conexao.commit()

    novo_item = conexao.execute(
        "SELECT * FROM itens WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()

    conexao.close()

    return dict(novo_item)
