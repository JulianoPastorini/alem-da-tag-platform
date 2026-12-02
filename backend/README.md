Markdown
# Além da Tag — Backend

API REST em Python/FastAPI que combina persistência relacional (PostgreSQL 16) e documental (MongoDB 7). A visão completa da arquitetura, decisões de modelagem, diagrama ER e guia de execução estão no [README principal](../README.md).

## Componentes

- `main.py`: rotas FastAPI, CORS e mapeamento de erros para HTTP.
- `database/db_sql.py`: consultas e operações PostgreSQL.
- `database/db_mongo.py`: operações MongoDB e tratamento da validação de documentos.
- `database/integracao.py`: composição dos dados relacionais e das avaliações.
- `database/schema.sql` e `database/seed.sql`: estrutura e dados iniciais PostgreSQL.
- `database/mongo_init.js`: coleção, `$jsonSchema`, índice e avaliações iniciais MongoDB.
- [Modelo ER](database/modelo_er.md): diagrama Mermaid e regras de integridade.

## Executar no Windows PowerShell

Execute todos os comandos a partir desta pasta (`backend/`).

### Iniciar os bancos

```powershell
docker compose up -d
```

PostgreSQL: `localhost:5432`, banco `alem_da_tag`.  
MongoDB: `localhost:27017`, banco `alem_da_tag_nosql`.  
Credenciais locais de desenvolvimento: `alem_da_tag` / `alem_da_tag_dev`.

Para aplicar os scripts, siga os comandos de inicialização SQL e MongoDB no [README principal](../README.md#como-executar-windows-powershell). **Os scripts recriam tabelas e a coleção de avaliações e, portanto, apagam os dados anteriores desses objetos.**

### Criar o ambiente e executar a demonstração

```powershell
uv venv --clear
uv pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
python database\integracao.py
```

### Iniciar a API

```powershell
uvicorn main:app --reload
```

Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)