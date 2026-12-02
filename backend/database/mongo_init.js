db = db.getSiblingDB('alem_da_tag_nosql');

// Remove a coleção antiga se existir para recriar com as regras atualizadas
db.avaliacoes.drop();

// Cria a coleção com validação rígida ($jsonSchema + minimum/maximum + pattern regex)
db.createCollection("avaliacoes", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["trilha_id", "usuario_nome", "usuario_email", "nota", "comentario", "criado_em"],
      properties: {
        trilha_id: {
          bsonType: "int",
          minimum: 1,
          description: "ID inteiro da trilha vinda do PostgreSQL (obrigatório)"
        },
        usuario_nome: {
          bsonType: "string",
          minLength: 2,
          description: "Nome do membro avaliador"
        },
        usuario_email: {
          bsonType: "string",
          pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
          description: "E-mail válido obrigatório validado por Regex"
        },
        nota: {
          bsonType: "int",
          minimum: 1,
          maximum: 5,
          description: "Nota inteira de 1 a 5 estrelas"
        },
        comentario: {
          bsonType: "string",
          minLength: 5,
          maxLength: 500,
          description: "Texto do feedback com no mínimo 5 caracteres"
        },
        criado_em: {
          bsonType: "date",
          description: "Data da avaliação"
        }
      }
    }
  },
  validationLevel: "strict",
  validationAction: "error"
});

// Cria índice composto para acelerar a busca de avaliações por trilha e ordenação por nota
db.avaliacoes.createIndex({ trilha_id: 1, nota: -1 }, { name: "idx_trilha_nota" });

// Insere avaliações iniciais válidas
db.avaliacoes.insertMany([
  {
    trilha_id: NumberInt(1),
    usuario_nome: "Lucas Mendes",
    usuario_email: "lucas.dev@exemplo.com",
    nota: NumberInt(5),
    comentario: "Contrato de eventos muito claro, apliquei direto no GTM da empresa.",
    criado_em: new Date()
  },
  {
    trilha_id: NumberInt(1),
    usuario_nome: "Mariana Costa",
    usuario_email: "mariana.data@exemplo.com",
    nota: NumberInt(5),
    comentario: "Excelente explicação sobre schema e consentimento.",
    criado_em: new Date()
  },
  {
    trilha_id: NumberInt(2),
    usuario_nome: "Lucas Mendes",
    usuario_email: "lucas.dev@exemplo.com",
    nota: NumberInt(5),
    comentario: "AEP e XDM explicados sem enrolação.",
    criado_em: new Date()
  },
  {
    trilha_id: NumberInt(3),
    usuario_nome: "Mariana Costa",
    usuario_email: "mariana.data@exemplo.com",
    nota: NumberInt(4),
    comentario: "Ótimos exemplos práticos de SQL e Pandas.",
    criado_em: new Date()
  }
]);