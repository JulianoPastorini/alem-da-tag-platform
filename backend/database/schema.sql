-- Limpa tabelas se já existirem (útil para resetar testes)
DROP TABLE IF EXISTS inscricoes CASCADE;
DROP TABLE IF EXISTS trilhas CASCADE;
DROP TABLE IF EXISTS membros CASCADE;
DROP TABLE IF EXISTS autores CASCADE;

-- 1. Tabela de Autores / Instrutores
CREATE TABLE autores (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cargo VARCHAR(120) NOT NULL,
    github_url VARCHAR(255)
);

-- 2. Tabela de Trilhas / Playbooks
CREATE TABLE trilhas (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    nivel VARCHAR(40) NOT NULL CHECK (nivel IN ('Iniciante', 'Intermediário', 'Avançado')),
    carga_horaria INTEGER NOT NULL CHECK (carga_horaria > 0),
    autor_id INTEGER NOT NULL REFERENCES autores(id) ON DELETE RESTRICT
);

-- 3. Tabela de Membros da Comunidade
CREATE TABLE membros (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Tabela Associativa de Inscrições (N:N entre Membros e Trilhas)
CREATE TABLE inscricoes (
    id SERIAL PRIMARY KEY,
    membro_id INTEGER NOT NULL REFERENCES membros(id) ON DELETE CASCADE,
    trilha_id INTEGER NOT NULL REFERENCES trilhas(id) ON DELETE CASCADE,
    data_inscricao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (membro_id, trilha_id)
);