SELECT l.genero                          AS genero,
       COUNT(p.id_pedido)                AS total_pedidos,
       NVL(SUM(p.quantidade), 0)         AS unidades_vendidas,
       NVL(SUM(p.quantidade * l.preco), 0) AS valor_total
FROM livros l
LEFT JOIN pedidos p ON p.id_livro = l.id_livro
GROUP BY l.genero
ORDER BY valor_total DESC
