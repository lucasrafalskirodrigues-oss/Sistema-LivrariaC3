"""Menus e constantes da aplicação."""

TABELAS = ["autores", "livros", "pedidos"]

MENU_PRINCIPAL = """
  1 - Relatórios
  2 - Inserir Documentos
  3 - Remover Documentos
  4 - Atualizar Documentos
  0 - Sair
"""

MENU_RELATORIOS = """
  1 - Vendas por Gênero        (agregação: $group)
  2 - Vendas por Autor         (agregação + $lookup)
  3 - Pedidos Detalhados       (junção: $lookup)
  0 - Voltar ao Menu Principal
"""

MENU_ENTIDADES = """
  1 - Autores
  2 - Livros
  3 - Pedidos
  0 - Voltar ao Menu Principal
"""
