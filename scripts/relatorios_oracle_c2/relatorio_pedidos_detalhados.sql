SELECT p.id_pedido                            AS pedido,
       TO_CHAR(p.data_pedido, 'DD/MM/YYYY')   AS data,
       p.cliente                              AS cliente,
       l.titulo                               AS livro,
       a.nome                                 AS autor,
       p.quantidade                           AS qtd,
       p.quantidade * l.preco                 AS valor_total
FROM pedidos p
JOIN livros l  ON l.id_livro = p.id_livro
JOIN autores a ON a.id_autor = l.id_autor
ORDER BY p.data_pedido, p.id_pedido
