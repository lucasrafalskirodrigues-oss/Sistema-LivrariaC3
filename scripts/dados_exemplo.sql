-- Dados de exemplo (opcional) para testar relatórios
INSERT INTO autores (id_autor, nome, nacionalidade) VALUES (seq_autores.NEXTVAL, 'Machado de Assis', 'Brasileira');
INSERT INTO autores (id_autor, nome, nacionalidade) VALUES (seq_autores.NEXTVAL, 'George Orwell', 'Britânica');
INSERT INTO autores (id_autor, nome, nacionalidade) VALUES (seq_autores.NEXTVAL, 'Clarice Lispector', 'Brasileira');
INSERT INTO autores (id_autor, nome, nacionalidade) VALUES (seq_autores.NEXTVAL, 'Frans Kafka', 'Austríaco');

INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, 'Dom Casmurro', 'Romance', 39.90, 15, 1);
INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, 'Memórias Póstumas de Brás Cubas', 'Romance', 44.90, 10, 1);
INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, '1984', 'Ficção Científica', 49.90, 20, 2);
INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, 'A Revolução dos Bichos', 'Fábula', 29.90, 25, 2);
INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, 'A Hora da Estrela', 'Romance', 34.90, 8, 3);
INSERT INTO livros (id_livro, titulo, genero, preco, estoque, id_autor) VALUES (seq_livros.NEXTVAL, 'A Metamorfose', 'Romance', 50.99, 10, 4);

INSERT INTO pedidos (id_pedido, id_livro, cliente, quantidade, data_pedido) VALUES (seq_pedidos.NEXTVAL, 1, 'Ana Souza', 2, TO_DATE('10/10/2026','DD/MM/YYYY'));
INSERT INTO pedidos (id_pedido, id_livro, cliente, quantidade, data_pedido) VALUES (seq_pedidos.NEXTVAL, 3, 'Bruno Lima', 1, TO_DATE('12/10/2026','DD/MM/YYYY'));
INSERT INTO pedidos (id_pedido, id_livro, cliente, quantidade, data_pedido) VALUES (seq_pedidos.NEXTVAL, 4, 'Carla Dias', 3, TO_DATE('15/10/2026','DD/MM/YYYY'));
INSERT INTO pedidos (id_pedido, id_livro, cliente, quantidade, data_pedido) VALUES (seq_pedidos.NEXTVAL, 5, 'Diego Alves', 1, TO_DATE('20/10/2026','DD/MM/YYYY'));
COMMIT;
