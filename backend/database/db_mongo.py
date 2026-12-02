from datetime import datetime, timezone
from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import WriteError

MONGO_URI = "mongodb://alem_da_tag:alem_da_tag_dev@localhost:27017/?authSource=admin"
DB_NAME = "alem_da_tag_nosql"


def get_collection():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    return db["avaliacoes"]


# --- CREATE (Insere respeitando $jsonSchema e Regex) ---
def criar_avaliacao(trilha_id: int, usuario_nome: str, usuario_email: str, nota: int, comentario: str):
    col = get_collection()
    documento = {
        "trilha_id": int(trilha_id),
        "usuario_nome": usuario_nome,
        "usuario_email": usuario_email,
        "nota": int(nota),
        "comentario": comentario,
        "criado_em": datetime.now(timezone.utc),
    }
    try:
        resultado = col.insert_one(documento)
        documento["_id"] = str(resultado.inserted_id)
        return {"sucesso": True, "dados": documento}
    except WriteError as e:
        if e.code != 121:
            raise
        return {
            "sucesso": False,
            "erro": "Documento rejeitado pelo $jsonSchema/Regex do MongoDB",
            "detalhes": str(e),
        }


# --- READ (Busca comentários e calcula média usando o índice idx_trilha_nota) ---
def listar_avaliacoes_por_trilha(trilha_id: int):
    col = get_collection()
    docs = list(col.find({"trilha_id": int(trilha_id)}).sort("nota", -1))
    for doc in docs:
        doc["_id"] = str(doc["_id"])

    if not docs:
        return {"nota_media": 0.0, "total_avaliacoes": 0, "comentarios": []}

    media = round(sum(d["nota"] for d in docs) / len(docs), 1)
    return {
        "nota_media": media,
        "total_avaliacoes": len(docs),
        "comentarios": docs,
    }


# --- UPDATE (Editar comentário de uma avaliação) ---
def atualizar_comentario_avaliacao(avaliacao_id: str, novo_comentario: str):
    col = get_collection()
    res = col.update_one(
        {"_id": ObjectId(avaliacao_id)},
        {"$set": {"comentario": novo_comentario}},
    )
    return res.matched_count > 0


# --- DELETE (Remover avaliação) ---
def deletar_avaliacao(avaliacao_id: str):
    col = get_collection()
    res = col.delete_one({"_id": ObjectId(avaliacao_id)})
    return res.deleted_count > 0