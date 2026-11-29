from datetime import datetime

from pymongo.errors import DuplicateKeyError

from conexion.mongo_queries import MongoQueries
from model.autor import Autor
from model.livro import Livro
from model.pedido import Pedido

FORMATO_DATA = "%d/%m/%Y"


def _para_datetime(texto):
    """'DD/MM/AAAA' -> datetime (BSON Date). Sem data informada, usa o dia de hoje."""
    if not texto:
        hoje = datetime.now()
        return datetime(hoje.year, hoje.month, hoje.day)
    try:
        return datetime.strptime(texto, FORMATO_DATA)
    except ValueError:
        raise ValueError("Data inválida. Use DD/MM/AAAA.")


class ControllerPedido:
    COLECAO = "pedidos"

    # ---------- consultas ----------
    def existe(self, id_pedido):
        with MongoQueries() as m:
            return m.db[self.COLECAO].count_documents({"id_pedido": int(id_pedido)}, limit=1) > 0

    def buscar(self, id_pedido):
        pipeline = [
            {"$match": {"id_pedido": int(id_pedido)}},
            {"$lookup": {"from": "livros", "localField": "id_livro",
                         "foreignField": "id_livro", "as": "livro"}},
            {"$unwind": {"path": "$livro", "preserveNullAndEmptyArrays": True}},
            {"$lookup": {"from": "autores", "localField": "livro.id_autor",
                         "foreignField": "id_autor", "as": "autor"}},
            {"$unwind": {"path": "$autor", "preserveNullAndEmptyArrays": True}},
        ]
        with MongoQueries() as m:
            docs = list(m.db[self.COLECAO].aggregate(pipeline))
        if not docs:
            return None
        d = docs[0]
        a, l = d.get("autor"), d.get("livro")
        autor = Autor(a["id_autor"], a["nome"], a.get("nacionalidade")) if a else None
        livro = (Livro(l["id_livro"], l["titulo"], l["genero"], float(l["preco"]),
                       int(l["estoque"]), autor) if l else None)
        return Pedido(d["id_pedido"], livro, d["cliente"], int(d["quantidade"]),
                      d["data_pedido"].strftime(FORMATO_DATA))

    def listar(self):
        pipeline = [
            {"$lookup": {"from": "livros", "localField": "id_livro",
                         "foreignField": "id_livro", "as": "livro"}},
            {"$unwind": {"path": "$livro", "preserveNullAndEmptyArrays": True}},
            {"$sort": {"id_pedido": 1}},
        ]
        with MongoQueries() as m:
            linhas = [(d["id_pedido"], d["cliente"], d.get("livro", {}).get("titulo"),
                       d["quantidade"], d["data_pedido"].strftime(FORMATO_DATA))
                      for d in m.db[self.COLECAO].aggregate(pipeline)]
        return ["id_pedido", "cliente", "livro", "quantidade", "data_pedido"], linhas

    # ---------- validação ----------
    def _validar(self, pedido):
        if not (pedido.get_cliente() or "").strip():
            raise ValueError("O cliente é obrigatório.")
        if pedido.get_quantidade() is None or int(pedido.get_quantidade()) <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        livro = pedido.get_livro()
        if livro is None:
            raise ValueError("O livro é obrigatório.")
        with MongoQueries() as m:
            if m.db["livros"].count_documents({"id_livro": int(livro.get_id_livro())}, limit=1) == 0:
                raise ValueError("Livro não encontrado: cadastre o livro antes do pedido.")
        _para_datetime(pedido.get_data_pedido())  # valida o formato

    # ---------- escrita ----------
    def inserir(self, pedido):
        self._validar(pedido)
        for _ in range(3):
            with MongoQueries() as m:
                col = m.db[self.COLECAO]
                ultimo = col.find_one({}, {"id_pedido": 1}, sort=[("id_pedido", -1)])
                novo_id = (ultimo["id_pedido"] if ultimo else 0) + 1
                try:
                    col.insert_one({"id_pedido": novo_id,
                                    "id_livro": int(pedido.get_livro().get_id_livro()),
                                    "cliente": pedido.get_cliente().strip(),
                                    "quantidade": int(pedido.get_quantidade()),
                                    "data_pedido": _para_datetime(pedido.get_data_pedido())})
                except DuplicateKeyError:
                    continue
            pedido.set_id_pedido(novo_id)
            return pedido
        raise ValueError("Não foi possível gerar um identificador único. Tente novamente.")

    def atualizar(self, pedido):
        self._validar(pedido)
        with MongoQueries() as m:
            r = m.db[self.COLECAO].update_one(
                {"id_pedido": int(pedido.get_id_pedido())},
                {"$set": {"id_livro": int(pedido.get_livro().get_id_livro()),
                          "cliente": pedido.get_cliente().strip(),
                          "quantidade": int(pedido.get_quantidade()),
                          "data_pedido": _para_datetime(pedido.get_data_pedido())}})
        if r.matched_count == 0:
            raise ValueError("Pedido não encontrado.")

    def contar_dependentes(self, id_pedido):
        return 0  # nenhuma coleção referencia pedidos

    def excluir(self, id_pedido, em_cascata=False):
        with MongoQueries() as m:
            m.db[self.COLECAO].delete_one({"id_pedido": int(id_pedido)})
        return True
