# Além da Tag

Plataforma de conteúdo técnico, trilhas de aprendizado e comunidade focada em **Data & Martech**.

Este projeto nasceu com um objetivo claro: sair de protótipos com dados estáticos e construir uma arquitetura real de back-end capaz de lidar com diferentes perfis de dados — combinando a rigidez transacional de um banco relacional com a flexibilidade orientada a leitura de um banco documental, expostos por uma API REST pronta para escalar junto ao front-end.

---

## Stack Tecnológica

| Camada | Tecnologia | Papel na Arquitetura |
| :--- | :--- | :--- |
| **API & Regras de Negócio** | Python 3 + FastAPI + Uvicorn | Camada de serviço REST, orquestração entre bancos e documentação OpenAPI/Swagger |
| **Banco Relacional** | PostgreSQL 16 (`psycopg2`) | Persistência estruturada de autores, trilhas, membros e matrículas |
| **Banco Não Relacional** | MongoDB 7 (`pymongo`) | Persistência flexível de avaliações, notas e comentários da comunidade |
| **Infraestrutura Local** | Docker Compose + `uv` | Isolamento dos bancos de dados e gerenciamento rápido de ambiente virtual |
| **Front-end (em integração)** | React + TypeScript + Vite | Interface web desacoplada (consumirá a API via CORS) |

---

## Decisões de Arquitetura: Por que dois bancos de dados?

Em vez de forçar todos os dados em uma única estrutura, a modelagem foi dividida conforme a natureza de cada problema que o sistema precisa resolver:

1. **O que exige integridade rígida foi para o PostgreSQL:**
   Autores, trilhas, contas de membros e inscrições possuem relacionamentos bem definidos e regras que não podem falhar (como impedir dois cadastros com o mesmo e-mail ou evitar matrículas duplicadas na mesma trilha). O modelo relacional garante isso nativamente com chaves primárias, chaves estrangeiras e restrições de unicidade.

2. **O que é orientado a leitura e feedback contínuo foi para o MongoDB:**
   Avaliações e comentários crescem rapidamente em volume, têm leitura frequente e não precisam travar tabelas transacionais de matrícula. Guardá-los como documentos no MongoDB mantém o domínio de feedback desacoplado e rápido para consultar e agregar médias.

3. **Como os dois mundos se conectam na aplicação:**
   Como não existe chave estrangeira física entre SGBDs distintos, a camada de integração em Python (`backend/database/integracao.py`) faz o papel de orquestrador usando o identificador `trilha_id` como elo lógico:

```text
PostgreSQL (trilhas + autores + contagem de inscritos via JOIN)
                          +
MongoDB    (avaliações + cálculo de nota média por trilha_id)
                          ↓
            Camada de Integração (Python)
                          ↓
      Resposta JSON unificada via API FastAPI
```

---

## Modelagem Relacional (PostgreSQL)

Para evitar redundância de dados e garantir consistência nas matrículas, o banco `alem_da_tag` foi estruturado em **4 tabelas relacionadas**, resolvendo o relacionamento **N:N** entre `membros` e `trilhas` por meio da tabela associativa `inscricoes`:

```mermaid
erDiagram
    autores ||--o{ trilhas : "cria (1:N)"
    membros ||--o{ inscricoes : "realiza (1:N)"
    trilhas ||--o{ inscricoes : "recebe (1:N)"

    autores {
        SERIAL id PK
        VARCHAR nome "NOT NULL"
        VARCHAR cargo "NOT NULL"
        VARCHAR github_url
    }

    trilhas {
        SERIAL id PK
        VARCHAR titulo "NOT NULL"
        VARCHAR categoria "NOT NULL"
        VARCHAR nivel "CHECK Iniciante / Intermediario / Avancado"
        INTEGER carga_horaria "CHECK > 0"
        INTEGER autor_id FK "ON DELETE RESTRICT"
    }

    membros {
        SERIAL id PK
        VARCHAR nome "NOT NULL"
        VARCHAR email UK "NOT NULL"
        VARCHAR senha_hash "NOT NULL"
        TIMESTAMP criado_em
    }

    inscricoes {
        SERIAL id PK
        INTEGER membro_id FK "ON DELETE CASCADE"
        INTEGER trilha_id FK "ON DELETE CASCADE"
        TIMESTAMP data_inscricao
    }
```

### Problemas resolvidos diretamente no banco relacional
* **Proteção contra exclusões acidentais (`ON DELETE RESTRICT`):** um autor não pode ser removido enquanto houver trilhas associadas a ele.
* **Limpeza automática de vínculos (`ON DELETE CASCADE`):** ao excluir um membro ou uma trilha, as inscrições dependentes são removidas sem deixar registros órfãos.
* **Bloqueio de duplicidade (`UNIQUE`):** impede e-mails duplicados em `membros` e garante, via `UNIQUE (membro_id, trilha_id)`, que um mesmo usuário não se matricule duas vezes na mesma trilha.
* **Domínio controlado (`CHECK`):** valida a carga horária (`> 0`) e restringe `nivel` a `Iniciante`, `Intermediário` ou `Avançado`.
* **Consulta combinada com `JOIN`:** em `backend/database/db_sql.py`, a listagem de trilhas combina `INNER JOIN` com `autores` (toda trilha possui autor) e `LEFT JOIN` com `inscricoes` + `COUNT(i.id)` — escolha proposital para que trilhas recém-criadas com zero inscritos continuem aparecendo com `total_inscritos: 0`.

---

## Modelagem Documental, Validação e Indexação (MongoDB)

Um dos riscos mais comuns ao adotar MongoDB é deixar a coleção completamente sem contrato e acabar armazenando notas inválidas, e-mails malformados ou campos ausentes. Para evitar isso, a governança foi aplicada diretamente no banco `alem_da_tag_nosql` (`backend/database/mongo_init.js`):

### 1. Contrato de Schema (`$jsonSchema`) e Regex (`pattern`)
A coleção `avaliacoes` opera com `validationLevel: "strict"` e `validationAction: "error"`:
* **Campos obrigatórios:** `trilha_id`, `usuario_nome`, `usuario_email`, `nota`, `comentario` e `criado_em`.
* **Regras de domínio e tamanho:** `trilha_id` inteiro (`>= 1`), `nota` inteira entre **`1` e `5`** (`minimum` / `maximum`), `usuario_nome` com `minLength: 2` e `comentario` entre `5` e `500` caracteres (`minLength` / `maxLength`).
* **Validação de e-mail via Expressão Regular (`pattern`):**
  ```regex
  ^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$
  ```
* **Tratamento na aplicação:** na rota `POST /avaliacoes`, a validação de formato foi mantida intencionalmente sob responsabilidade do MongoDB. Quando um documento viola o contrato, o banco retorna `WriteError` (código `121`), capturado em `db_mongo.py` e traduzido pela API em **HTTP 400** com o detalhamento da rejeição.

### 2. Estratégia de Indexação (`idx_trilha_nota`)
Foi criado um índice composto na coleção `avaliacoes`:

```javascript
db.avaliacoes.createIndex({ trilha_id: 1, nota: -1 }, { name: "idx_trilha_nota" });
```

**Por que este índice existe?** O padrão de leitura principal da plataforma (`listar_avaliacoes_por_trilha`) sempre filtra por `trilha_id` e ordena os resultados da maior nota para a menor (`sort("nota", -1)`). Sem esse índice composto, o MongoDB precisaria percorrer toda a coleção (*Collection Scan*) e ordenar os documentos em memória a cada acesso; com ele, o banco localiza o subconjunto exato da trilha já na ordem de exibição.

---

## Estrutura do Repositório

```text
alem-da-tag-platform/
├── backend/
│   ├── database/
│   │   ├── schema.sql        # DDL do PostgreSQL (tabelas, PKs, FKs, CHECK e UNIQUE)
│   │   ├── seed.sql          # Carga inicial de autores, trilhas, membros e inscrições
│   │   ├── mongo_init.js     # Coleção avaliacoes, $jsonSchema, Regex e índice composto
│   │   ├── modelo_er.md      # Diagrama ER dedicado e regras de integridade
│   │   ├── db_sql.py         # Camada de acesso a dados (CRUD + JOIN) no PostgreSQL
│   │   ├── db_mongo.py       # Camada de acesso a dados (CRUD + erro 121) no MongoDB
│   │   └── integracao.py     # Composição poliglota e rotina de validação em terminal
│   ├── docker-compose.yml    # Serviços PostgreSQL 16 e MongoDB 7
│   ├── main.py               # API FastAPI, CORS e mapeamento de erros HTTP
│   ├── requirements.txt      # Dependências Python
│   └── README.md             # Guia rápido exclusivo do back-end
├── frontend/                 # Aplicação React + TypeScript + Vite
├── analytics/                # Espaço reservado para telemetria e mensuração
└── figma-layout/             # Referências visuais de interface
```

---

## Principais Endpoints da API

| Método | Rota | Banco(s) | Finalidade |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | — | Healthcheck da API |
| `GET` | `/trilhas` | PostgreSQL + MongoDB | Lista trilhas (`JOIN`) com nota média e total de avaliações |
| `GET` | `/trilhas/{trilha_id}` | PostgreSQL + MongoDB | Detalhes completos de uma trilha com seus comentários |
| `PUT` | `/trilhas/{trilha_id}` | PostgreSQL | Atualiza a carga horária de uma trilha |
| `POST` | `/membros` | PostgreSQL | Cadastra novo membro (`409` para e-mail duplicado) |
| `POST` | `/inscricoes` | PostgreSQL | Matricula membro em uma trilha (`409` se já inscrito) |
| `DELETE` | `/inscricoes/{membro_id}/{trilha_id}` | PostgreSQL | Cancela uma matrícula |
| `POST` | `/avaliacoes` | MongoDB | Cria avaliação validada por `$jsonSchema` e Regex (`400` se inválida) |
| `PUT` | `/avaliacoes/{avaliacao_id}` | MongoDB | Edita comentário de uma avaliação existente |
| `DELETE` | `/avaliacoes/{avaliacao_id}` | MongoDB | Remove uma avaliação pelo `ObjectId` |

---

## Como Executar Localmente (Windows PowerShell)

### Pré-requisitos
* Docker Desktop em execução
* Python 3.12+ e [`uv`](https://docs.astral.sh/uv/) instalados

### 1. Subir os bancos de dados
A partir da pasta `backend/`:

```powershell
cd backend
docker compose up -d
```

### 2. Aplicar os scripts de estrutura, carga inicial e validação
```powershell
Get-Content -Encoding utf8 database/schema.sql | docker compose exec -T postgres psql -U alem_da_tag -d alem_da_tag
Get-Content -Encoding utf8 database/seed.sql | docker compose exec -T postgres psql -U alem_da_tag -d alem_da_tag
Get-Content -Encoding utf8 database/mongo_init.js | docker compose exec -T mongodb mongosh -u alem_da_tag -p alem_da_tag_dev --authenticationDatabase admin
```
*(Atenção: os scripts recriam as tabelas e a coleção `avaliacoes`, restaurando o estado inicial de desenvolvimento.)*

### 3. Configurar o ambiente Python e validar a integração no terminal
```powershell
uv venv --clear
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
python database\integracao.py
```

### 4. Iniciar a API REST
```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Com o servidor ativo, acesse a documentação interativa (Swagger UI) em:
**[http://localhost:8000/docs](http://localhost:8000/docs)**

---

## Testando a Proteção de Schema na Prática

No Swagger UI (`POST /avaliacoes`), envie o payload inválido abaixo para observar o MongoDB rejeitando simultaneamente o formato do e-mail (Regex), o intervalo da nota (`1..5`) e o tamanho mínimo do comentário (`minLength: 5`):

```json
{
  "trilha_id": 1,
  "usuario_nome": "Teste",
  "usuario_email": "email-invalido",
  "nota": 9,
  "comentario": "Oi"
}
```

A API retornará **HTTP `400 Bad Request`** com o detalhamento da rejeição do `$jsonSchema` sem gravar o documento no banco.

---

## Autor

**Juliano Pastorini Amaral**  
[GitHub](https://github.com/JulianoPastorini)