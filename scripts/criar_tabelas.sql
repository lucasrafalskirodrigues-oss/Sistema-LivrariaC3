-- =====================================================
-- Sistema de Gerenciamento de Livraria - Oracle
-- Execute este script no SQL Developer (ou sqlplus)
-- =====================================================

-- Para recriar do zero, execute antes: scripts/dropar_tabelas.sql

CREATE SEQUENCE seq_autores  START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_livros   START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_pedidos  START WITH 1 INCREMENT BY 1 NOCACHE;

CREATE TABLE autores (
    id_autor       NUMBER(10)    NOT NULL,
    nome           VARCHAR2(100) NOT NULL,
    nacionalidade  VARCHAR2(50),
    CONSTRAINT pk_autores PRIMARY KEY (id_autor)
);

CREATE TABLE livros (
    id_livro   NUMBER(10)    NOT NULL,
    titulo     VARCHAR2(150) NOT NULL,
    genero     VARCHAR2(50)  NOT NULL,
    preco      NUMBER(10,2)  NOT NULL,
    estoque    NUMBER(6)     DEFAULT 0 NOT NULL,
    id_autor   NUMBER(10)    NOT NULL,
    CONSTRAINT pk_livros PRIMARY KEY (id_livro),
    CONSTRAINT fk_livros_autores FOREIGN KEY (id_autor) REFERENCES autores (id_autor),
    CONSTRAINT ck_livros_preco CHECK (preco > 0),
    CONSTRAINT ck_livros_estoque CHECK (estoque >= 0)
);

CREATE TABLE pedidos (
    id_pedido    NUMBER(10)    NOT NULL,
    id_livro     NUMBER(10)    NOT NULL,
    cliente      VARCHAR2(100) NOT NULL,
    quantidade   NUMBER(4)     NOT NULL,
    data_pedido  DATE          DEFAULT SYSDATE NOT NULL,
    CONSTRAINT pk_pedidos PRIMARY KEY (id_pedido),
    CONSTRAINT fk_pedidos_livros FOREIGN KEY (id_livro) REFERENCES livros (id_livro),
    CONSTRAINT ck_pedidos_qtd CHECK (quantidade > 0)
);
