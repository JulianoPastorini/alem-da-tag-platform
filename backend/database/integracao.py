if __package__:
    from .db_sql import (
        listar_trilhas_com_autor,
        buscar_trilha_por_id,
        atualizar_carga_trilha,
    )
    from .db_mongo import (
        listar_avaliacoes_por_trilha,
        criar_avaliacao,
        atualizar_comentario_avaliacao,
        deletar_avaliacao,
    )
else:
    from db_sql import (
        listar_trilhas_com_autor,
        buscar_trilha_por_id,
        atualizar_carga_trilha,
    )
    from db_mongo import (
        listar_avaliacoes_por_trilha,
        criar_avaliacao,
        atualizar_comentario_avaliacao,
        deletar_avaliacao,
    )


def obter_trilha_completa(trilha_id: int):
    """Integração Poliglota: une dados relacionais (JOIN SQL) + avaliações (MongoDB)."""
    trilha_sql = buscar_trilha_por_id(trilha_id)
    if not trilha_sql:
        return None

    dados_mongo = listar_avaliacoes_por_trilha(trilha_id)
    return {
        **trilha_sql,
        "nota_media": dados_mongo["nota_media"],
        "total_avaliacoes": dados_mongo["total_avaliacoes"],
        "avaliacoes": dados_mongo["comentarios"],
    }


def listar_todas_trilhas_completas():
    trilhas = listar_trilhas_com_autor()
    resultado = []
    for t in trilhas:
        dados_mongo = listar_avaliacoes_por_trilha(t["id"])
        resultado.append({
            **t,
            "nota_media": dados_mongo["nota_media"],
            "total_avaliacoes": dados_mongo["total_avaliacoes"],
        })
    return resultado


if __name__ == "__main__":
    print("=== 1. TESTE DE INTEGRAÇÃO POLIGLOTA (PostgreSQL JOIN + MongoDB) ===")
    trilha = obter_trilha_completa(1)
    print(f"Trilha: {trilha['titulo']} | Autor: {trilha['autor_nome']}")
    print(f"Inscritos (SQL): {trilha['total_inscritos']} | Nota Média (Mongo): {trilha['nota_media']} ★")
    print(f"Comentários (Mongo): {len(trilha['avaliacoes'])} encontrados\n")

    print("=== 2. TESTE DE BLOQUEIO DO $jsonSchema / REGEX NO MONGODB ===")
    invalido = criar_avaliacao(1, "Teste", "email-errado", 9, "Oi")
    print("Resultado inserção inválida:", invalido["sucesso"], "-", invalido["erro"], "\n")

    print("=== 3. TESTE CRUD COMPLETO NO MONGODB (Create -> Update -> Delete) ===")
    criado = criar_avaliacao(1, "Juliano Teste", "juliano@teste.com", 5, "Avaliação de teste automatizado.")
    doc_id = criado["dados"]["_id"]
    print("Criado ID:", doc_id)
    atualizado = atualizar_comentario_avaliacao(doc_id, "Comentário editado com sucesso!")
    print("Atualizado:", atualizado)
    deletado = deletar_avaliacao(doc_id)
    print("Deletado:", deletado)