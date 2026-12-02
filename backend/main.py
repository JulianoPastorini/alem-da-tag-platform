import psycopg2
from bson.errors import InvalidId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo.errors import WriteError

from database.db_mongo import (
    atualizar_comentario_avaliacao,
    criar_avaliacao,
    deletar_avaliacao,
)
from database.db_sql import (
    atualizar_carga_trilha,
    cancelar_inscricao,
    criar_membro,
    inscrever_membro,
)
from database.integracao import (
    listar_todas_trilhas_completas,
    obter_trilha_completa,
)


app = FastAPI(title="Além da Tag")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AtualizacaoCarga(BaseModel):
    carga_horaria: int


class NovoMembro(BaseModel):
    nome: str
    email: str
    senha_hash: str


class NovaInscricao(BaseModel):
    membro_id: int
    trilha_id: int


class NovaAvaliacao(BaseModel):
    trilha_id: int
    usuario_nome: str
    usuario_email: str
    nota: int
    comentario: str


class AtualizacaoComentario(BaseModel):
    comentario: str


@app.get("/")
def healthcheck():
    return {"status": "ok"}


@app.get("/trilhas")
def listar_trilhas():
    return listar_todas_trilhas_completas()


@app.get("/trilhas/{trilha_id}")
def obter_trilha(trilha_id: int):
    trilha = obter_trilha_completa(trilha_id)
    if trilha is None:
        raise HTTPException(status_code=404, detail="Trilha não encontrada")
    return trilha


@app.put("/trilhas/{trilha_id}")
def atualizar_trilha(trilha_id: int, dados: AtualizacaoCarga):
    trilha = atualizar_carga_trilha(trilha_id, dados.carga_horaria)
    if trilha is None:
        raise HTTPException(status_code=404, detail="Trilha não encontrada")
    return trilha


@app.post("/membros")
def cadastrar_membro(membro: NovoMembro):
    try:
        return criar_membro(membro.nome, membro.email, membro.senha_hash)
    except psycopg2.errors.UniqueViolation as exc:
        raise HTTPException(status_code=409, detail="E-mail já cadastrado") from exc


@app.post("/inscricoes")
def cadastrar_inscricao(inscricao: NovaInscricao):
    try:
        return inscrever_membro(inscricao.membro_id, inscricao.trilha_id)
    except psycopg2.errors.UniqueViolation as exc:
        raise HTTPException(status_code=409, detail="Inscrição já existe") from exc
    except psycopg2.errors.ForeignKeyViolation as exc:
        raise HTTPException(
            status_code=400,
            detail="Membro ou trilha não encontrados",
        ) from exc


@app.delete("/inscricoes/{membro_id}/{trilha_id}")
def remover_inscricao(membro_id: int, trilha_id: int):
    if not cancelar_inscricao(membro_id, trilha_id):
        raise HTTPException(status_code=404, detail="Inscrição não encontrada")
    return {"sucesso": True}


@app.post("/avaliacoes")
def cadastrar_avaliacao(avaliacao: NovaAvaliacao):
    resultado = criar_avaliacao(
        avaliacao.trilha_id,
        avaliacao.usuario_nome,
        avaliacao.usuario_email,
        avaliacao.nota,
        avaliacao.comentario,
    )
    if not resultado["sucesso"]:
        raise HTTPException(status_code=400, detail=resultado)
    return resultado


@app.put("/avaliacoes/{avaliacao_id}")
def editar_avaliacao(avaliacao_id: str, dados: AtualizacaoComentario):
    try:
        atualizada = atualizar_comentario_avaliacao(
            avaliacao_id,
            dados.comentario,
        )
    except InvalidId as exc:
        raise HTTPException(status_code=400, detail="ID de avaliação inválido") from exc
    except WriteError as exc:
        if exc.code == 121:
            raise HTTPException(
                status_code=400,
                detail="Comentário rejeitado pelo $jsonSchema do MongoDB",
            ) from exc
        raise

    if not atualizada:
        raise HTTPException(status_code=404, detail="Avaliação não encontrada")
    return {"sucesso": True}


@app.delete("/avaliacoes/{avaliacao_id}")
def remover_avaliacao(avaliacao_id: str):
    try:
        removida = deletar_avaliacao(avaliacao_id)
    except InvalidId as exc:
        raise HTTPException(status_code=400, detail="ID de avaliação inválido") from exc

    if not removida:
        raise HTTPException(status_code=404, detail="Avaliação não encontrada")
    return {"sucesso": True}
