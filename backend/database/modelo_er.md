# Modelo Entidade-Relacionamento

O diagrama representa as tabelas e restrições definidas em `schema.sql`.

```mermaid
erDiagram
    AUTORES {
        SERIAL id PK
        VARCHAR nome "VARCHAR(120) NOT NULL"
        VARCHAR cargo "VARCHAR(120) NOT NULL"
        VARCHAR github_url "VARCHAR(255), nullable"
    }

    TRILHAS {
        SERIAL id PK
        VARCHAR titulo "VARCHAR(150) NOT NULL"
        VARCHAR categoria "VARCHAR(60) NOT NULL"
        VARCHAR nivel "VARCHAR(40) NOT NULL; CHECK: Iniciante, Intermediário ou Avançado"
        INTEGER carga_horaria "NOT NULL; CHECK > 0"
        INTEGER autor_id FK "NOT NULL"
    }

    MEMBROS {
        SERIAL id PK
        VARCHAR nome "VARCHAR(120) NOT NULL"
        VARCHAR email UK "VARCHAR(150) NOT NULL; UNIQUE"
        VARCHAR senha_hash "VARCHAR(255) NOT NULL"
        TIMESTAMP criado_em "DEFAULT CURRENT_TIMESTAMP"
    }

    INSCRICOES {
        SERIAL id PK
        INTEGER membro_id FK "NOT NULL; parte de UNIQUE(membro_id, trilha_id)"
        INTEGER trilha_id FK "NOT NULL; parte de UNIQUE(membro_id, trilha_id)"
        TIMESTAMP data_inscricao "DEFAULT CURRENT_TIMESTAMP"
    }

    AUTORES ||--o{ TRILHAS : "autor_id"
    MEMBROS ||--o{ INSCRICOES : "membro_id"
    TRILHAS ||--o{ INSCRICOES : "trilha_id"
```

## Regras de integridade

- **Autores e trilhas:** cada trilha referencia um autor obrigatório. `ON DELETE RESTRICT` impede excluir um autor que ainda possua trilhas.
- **Membros e inscrições:** `inscricoes.membro_id` referencia um membro; `ON DELETE CASCADE` remove as inscrições desse membro quando ele é excluído.
- **Trilhas e inscrições:** `inscricoes.trilha_id` referencia uma trilha; `ON DELETE CASCADE` remove as inscrições dessa trilha quando ela é excluída.
- **Checks:** `trilhas.nivel` aceita apenas `Iniciante`, `Intermediário` ou `Avançado`; `carga_horaria` deve ser maior que zero.
- **Uniqueness:** `membros.email` é único. `UNIQUE (membro_id, trilha_id)` impede que o mesmo membro se inscreva duas vezes na mesma trilha.
- **N:N:** membros e trilhas têm relacionamento muitos-para-muitos, implementado pela entidade associativa `inscricoes`.
