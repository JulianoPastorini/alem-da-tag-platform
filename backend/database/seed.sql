INSERT INTO autores (nome, cargo, github_url) VALUES
('Juliano Pastorini', 'Data & Martech Analytics Lead', 'https://github.com/JulianoPastorini'),
('Vinícius Fonseca', 'Principal Martech Architect', 'https://github.com/viniciusfonseca'),
('Camila Santos', 'Senior Analytics Engineer', 'https://github.com/camilasantos');

INSERT INTO trilhas (titulo, categoria, nivel, carga_horaria, autor_id) VALUES
('Arquitetura de Data Layer & GTM', 'Martech', 'Intermediário', 6, 2),
('Adobe Analytics & AEP na Prática', 'Adobe Stack', 'Avançado', 8, 1),
('SQL & Python para Analytics', 'Dados & Analytics', 'Iniciante', 5, 3);

INSERT INTO membros (nome, email, senha_hash) VALUES
('Lucas Mendes', 'lucas.dev@exemplo.com', 'hash_seguro_123'),
('Mariana Costa', 'mariana.data@exemplo.com', 'hash_seguro_456');

INSERT INTO inscricoes (membro_id, trilha_id) VALUES
(1, 1),
(1, 2),
(2, 1),
(2, 3);