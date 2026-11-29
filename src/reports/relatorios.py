"""Relatórios: cada um é um pipeline de agregação executado direto no MongoDB.
Nenhuma junção ou soma é feita em Python: tudo ($lookup, $group, $sum...) roda no servidor."""
from decimal import Decimal

from conexion.mongo_queries import MongoQueries

# ---------------------------------------------------------------------------
# RELATÓRIO 1 - Vendas por gênero (sumarização: $group) -> coleção base: livros
# Livros sem pedidos entram com zero (equivale ao LEFT JOIN do projeto em Oracle).
# ---------------------------------------------------------------------------
PIPELINE_VENDAS_POR_GENERO = [
    {"$lookup": {"from": "pedidos", "localField": "id_livro",
                 "foreignField": "id_livro", "as": "pedidos"}},
    {"$addFields": {"unidades": {"$sum": "$pedidos.quantidade"}}},
    {"$group": {"_id": "$genero",
                "total_pedidos": {"$sum": {"$size": "$pedidos"}},
                "unidades_vendidas": {"$sum": "$unidades"},
                "valor_total": {"$sum": {"$multiply": ["$unidades", "$preco"]}}}},
    {"$project": {"_id": 0, "genero": "$_id", "total_pedidos": 1, "unidades_vendidas": 1,
                  "valor_total": {"$round": [{"$toDouble": "$valor_total"}, 2]}}},
    {"$sort": {"valor_total": -1, "genero": 1}},
]
COLUNAS_GENERO = ["genero", "total_pedidos", "unidades_vendidas", "valor_total"]

# ---------------------------------------------------------------------------
# RELATÓRIO 2 - Vendas por autor (junção + sumarização) -> coleção base: autores
# autores -> $lookup livros -> $lookup pedidos -> $group por autor
# ---------------------------------------------------------------------------
PIPELINE_VENDAS_POR_AUTOR = [
    {"$lookup": {"from": "livros", "localField": "id_autor",
                 "foreignField": "id_autor", "as": "livro"}},
    {"$unwind": {"path": "$livro", "preserveNullAndEmptyArrays": True}},
    {"$lookup": {"from": "pedidos", "localField": "livro.id_livro",
                 "foreignField": "id_livro", "as": "pedidos"}},
    {"$addFields": {"unidades": {"$sum": "$pedidos.quantidade"}}},
    {"$group": {"_id": {"id_autor": "$id_autor", "nome": "$nome"},
                "livros_cadastrados": {"$sum": {"$cond": [{"$ifNull": ["$livro.id_livro", False]}, 1, 0]}},
                "unidades_vendidas": {"$sum": "$unidades"},
                "valor_total": {"$sum": {"$multiply": ["$unidades", {"$ifNull": ["$livro.preco", 0]}]}}}},
    {"$project": {"_id": 0, "autor": "$_id.nome", "livros_cadastrados": 1, "unidades_vendidas": 1,
                  "valor_total": {"$round": [{"$toDouble": "$valor_total"}, 2]}}},
    {"$sort": {"valor_total": -1, "autor": 1}},
]
COLUNAS_AUTOR = ["autor", "livros_cadastrados", "unidades_vendidas", "valor_total"]

# ---------------------------------------------------------------------------
# RELATÓRIO 3 - Pedidos detalhados (junção: $lookup) -> coleção base: pedidos
# pedidos -> $lookup livros -> $lookup autores
# ---------------------------------------------------------------------------
PIPELINE_PEDIDOS_DETALHADOS = [
    {"$lookup": {"from": "livros", "localField": "id_livro",
                 "foreignField": "id_livro", "as": "livro"}},
    {"$unwind": "$livro"},
    {"$lookup": {"from": "autores", "localField": "livro.id_autor",
                 "foreignField": "id_autor", "as": "autor"}},
    {"$unwind": "$autor"},
    {"$project": {"_id": 0, "pedido": "$id_pedido",
                  "data": {"$dateToString": {"format": "%d/%m/%Y", "date": "$data_pedido"}},
                  "data_ordem": "$data_pedido",
                  "cliente": "$cliente", "livro": "$livro.titulo", "autor": "$autor.nome",
                  "qtd": "$quantidade",
                  "valor_total": {"$round": [{"$multiply": ["$quantidade", "$livro.preco"]}, 2]}}},
    {"$sort": {"data_ordem": 1, "pedido": 1}},
]
COLUNAS_PEDIDOS = ["pedido", "data", "cliente", "livro", "autor", "qtd", "valor_total"]


class Relatorios:
    @staticmethod
    def _formatar(valor):
        if valor is None:
            return "-"
        if isinstance(valor, (float, Decimal)):
            return f"{float(valor):.2f}"
        return str(valor)

    def tabela(self, colunas, linhas):
        """Imprime colunas/linhas alinhadas no console."""
        if not linhas:
            print("  (nenhum registro encontrado)")
            return
        dados = [[self._formatar(v) for v in l] for l in linhas]
        cabecalho = [c.replace("_", " ").upper() for c in colunas]
        larguras = [max(len(cabecalho[i]), *(len(l[i]) for l in dados)) for i in range(len(colunas))]
        sep = "+-" + "-+-".join("-" * w for w in larguras) + "-+"
        print(sep)
        print("| " + " | ".join(cabecalho[i].ljust(larguras[i]) for i in range(len(colunas))) + " |")
        print(sep)
        for l in dados:
            print("| " + " | ".join(l[i].ljust(larguras[i]) for i in range(len(colunas))) + " |")
        print(sep)
        print(f"  {len(dados)} registro(s)")

    def _agregar(self, colecao, pipeline, colunas):
        """Executa o pipeline no MongoDB e devolve (colunas, linhas) na ordem de 'colunas'."""
        with MongoQueries() as m:
            docs = list(m.db[colecao].aggregate(pipeline))
        return colunas, [tuple(d.get(c) for c in colunas) for d in docs]

    # métodos que devolvem os dados (úteis para testes)
    def dados_vendas_por_genero(self):
        return self._agregar("livros", PIPELINE_VENDAS_POR_GENERO, COLUNAS_GENERO)

    def dados_vendas_por_autor(self):
        return self._agregar("autores", PIPELINE_VENDAS_POR_AUTOR, COLUNAS_AUTOR)

    def dados_pedidos_detalhados(self):
        return self._agregar("pedidos", PIPELINE_PEDIDOS_DETALHADOS, COLUNAS_PEDIDOS)

    # métodos que imprimem o relatório
    def vendas_por_genero(self):
        self.tabela(*self.dados_vendas_por_genero())

    def vendas_por_autor(self):
        self.tabela(*self.dados_vendas_por_autor())

    def pedidos_detalhados(self):
        self.tabela(*self.dados_pedidos_detalhados())
