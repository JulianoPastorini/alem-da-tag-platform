import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "alem_da_tag",
    "user": "alem_da_tag",
    "password": "alem_da_tag_dev",
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)


# --- READ (Consulta com JOIN: Trilha + Autor + Total de Inscritos) ---
def listar_trilhas_com_autor():
    query = """
        SELECT 
            t.id,
            t.titulo,
            t.categoria,
            t.nivel,
            t.carga_horaria,
            a.nome AS autor_nome,
            a.cargo AS autor_cargo,
            COUNT(i.id) AS total_inscritos
        FROM trilhas t
        INNER JOIN autores a ON t.autor_id = a.id
        LEFT JOIN inscricoes i ON t.id = i.trilha_id
        GROUP BY t.id, a.nome, a.cargo
        ORDER BY t.id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]


def buscar_trilha_por_id(trilha_id: int):
    query = """
        SELECT 
            t.id,
            t.titulo,
            t.categoria,
            t.nivel,
            t.carga_horaria,
            a.nome AS autor_nome,
            a.cargo AS autor_cargo,
            COUNT(i.id) AS total_inscritos
        FROM trilhas t
        INNER JOIN autores a ON t.autor_id = a.id
        LEFT JOIN inscricoes i ON t.id = i.trilha_id
        WHERE t.id = %s
        GROUP BY t.id, a.nome, a.cargo;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (trilha_id,))
            row = cur.fetchone()
            return dict(row) if row else None


# --- CREATE (Membro e Inscrição) ---
def criar_membro(nome: str, email: str, senha_hash: str):
    query = """
        INSERT INTO membros (nome, email, senha_hash)
        VALUES (%s, %s, %s)
        RETURNING id, nome, email, criado_em;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (nome, email, senha_hash))
            conn.commit()
            return dict(cur.fetchone())


def inscrever_membro(membro_id: int, trilha_id: int):
    query = """
        INSERT INTO inscricoes (membro_id, trilha_id)
        VALUES (%s, %s)
        RETURNING id, membro_id, trilha_id, data_inscricao;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (membro_id, trilha_id))
            conn.commit()
            return dict(cur.fetchone())


# --- UPDATE (Atualizar nível ou carga horária da trilha) ---
def atualizar_carga_trilha(trilha_id: int, nova_carga: int):
    query = """
        UPDATE trilhas
        SET carga_horaria = %s
        WHERE id = %s
        RETURNING id, titulo, carga_horaria;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (nova_carga, trilha_id))
            conn.commit()
            row = cur.fetchone()
            return dict(row) if row else None


# --- DELETE (Cancelar inscrição) ---
def cancelar_inscricao(membro_id: int, trilha_id: int):
    query = """
        DELETE FROM inscricoes
        WHERE membro_id = %s AND trilha_id = %s
        RETURNING id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (membro_id, trilha_id))
            conn.commit()
            return cur.fetchone() is not None