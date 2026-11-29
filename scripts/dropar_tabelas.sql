-- Remove todos os objetos do sistema (use antes de recriar)
DROP TABLE pedidos CASCADE CONSTRAINTS;
DROP TABLE livros CASCADE CONSTRAINTS;
DROP TABLE autores CASCADE CONSTRAINTS;
DROP SEQUENCE seq_pedidos;
DROP SEQUENCE seq_livros;
DROP SEQUENCE seq_autores;
