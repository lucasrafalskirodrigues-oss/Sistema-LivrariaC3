SELECT a.nome                            AS autor,
       COUNT(DISTINCT l.id_livro)        AS livros_cadastrados,
       NVL(SUM(p.quantidade), 0)         AS unidades_vendidas,
       NVL(SUM(p.quantidade * l.preco), 0) AS valor_total
FROM autores a
LEFT JOIN livros l  ON l.id_autor = a.id_autor
LEFT JOIN pedidos p ON p.id_livro = l.id_livro
GROUP BY a.nome
ORDER BY valor_total DESC
