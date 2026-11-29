from pymongo.errors import DuplicateKeyError

from conexion.mongo_queries import MongoQueries
from controller.controller_autor import COLLATION_CI
from model.autor import Autor
from model.livro import Livro


class ControllerLivro:
    COLECAO = "livros"

    # ---------- consultas ----------
    def existe(self, id_livro):
        with MongoQueries() as m:
            return m.db[self.COLECAO].count_documents({"id_livro": int(id_livro)}, limit=1) > 0

    def existe_titulo_autor(self, titulo, id_autor, ignorar_id=None):
        filtro = {"titulo": titulo, "id_autor": int(id_autor)}
        if ignorar_id is not None:
            filtro["id_livro"] = {"$ne": int(ignorar_id)}
        with MongoQueries() as m:
            return m.db[self.COLECAO].count_documents(filtro, collation=COLLATION_CI, limit=1) > 0

    def buscar(self, id_livro):
        pipeline = [
            {"$match": {"id_livro": int(id_livro)}},
            {"$lookup": {"from": "autores", "localField": "id_autor",
                         "foreignField": "id_autor", "as": "autor"}},
            {"$unwind": {"path": "$autor", "preserveNullAndEmptyArrays": True}},
        ]
        with MongoQueries() as m:
            docs = list(m.db[self.COLECAO].aggregate(pipeline))
        if not docs:
            return None
        d = docs[0]
        a = d.get("autor")
        autor = Autor(a["id_autor"], a["nome"], a.get("nacionalidade")) if a else None
        return Livro(d["id_livro"], d["titulo"], d["genero"], float(d["preco"]),
                     int(d["estoque"]), autor)

    def listar(self):
        pipeline = [
            {"$lookup": {"from": "autores", "localField": "id_autor",
                         "foreignField": "id_autor", "as": "autor"}},
            {"$unwind": {"path": "$autor", "preserveNullAndEmptyArrays": True}},
            {"$sort": {"id_livro": 1}},
        ]
        with MongoQueries() as m:
            linhas = [(d["id_livro"], d["titulo"], d.get("autor", {}).get("nome"), d["genero"],
                       d["preco"], d["estoque"]) for d in m.db[self.COLECAO].aggregate(pipeline)]
        return ["id_livro", "titulo", "autor", "genero", "preco", "estoque"], linhas

    # ---------- validação ----------
    def _validar(self, livro, ignorar_id=None):
        if not (livro.get_titulo() or "").strip():
            raise ValueError("O título é obrigatório.")
        if not (livro.get_genero() or "").strip():
            raise ValueError("O gênero é obrigatório.")
        if livro.get_preco() is None or float(livro.get_preco()) <= 0:
            raise ValueError("O preço deve ser maior que zero.")
        if livro.get_estoque() is None or int(livro.get_estoque()) < 0:
            raise ValueError("O estoque não pode ser negativo.")
        autor = livro.get_autor()
        if autor is None:
            raise ValueError("O autor é obrigatório.")
        with MongoQueries() as m:
            if m.db["autores"].count_documents({"id_autor": int(autor.get_id_autor())}, limit=1) == 0:
                raise ValueError("Autor não encontrado: cadastre o autor antes do livro.")
        if self.existe_titulo_autor(livro.get_titulo().strip(), autor.get_id_autor(), ignorar_id):
            raise ValueError("Esse autor já possui um livro com esse título.")

    # ---------- escrita ----------
    def inserir(self, livro):
        self._validar(livro)
        for _ in range(3):
            with MongoQueries() as m:
                col = m.db[self.COLECAO]
                ultimo = col.find_one({}, {"id_livro": 1}, sort=[("id_livro", -1)])
                novo_id = (ultimo["id_livro"] if ultimo else 0) + 1
                try:
                    col.insert_one({"id_livro": novo_id, "titulo": livro.get_titulo().strip(),
                                    "genero": livro.get_genero().strip(),
                                    "preco": float(livro.get_preco()),
                                    "estoque": int(livro.get_estoque()),
                                    "id_autor": int(livro.get_autor().get_id_autor())})
                except DuplicateKeyError:
                    continue
            livro.set_id_livro(novo_id)
            return livro
        raise ValueError("Não foi possível gerar um identificador único. Tente novamente.")

    def atualizar(self, livro):
        self._validar(livro, ignorar_id=livro.get_id_livro())
        with MongoQueries() as m:
            r = m.db[self.COLECAO].update_one(
                {"id_livro": int(livro.get_id_livro())},
                {"$set": {"titulo": livro.get_titulo().strip(),
                          "genero": livro.get_genero().strip(),
                          "preco": float(livro.get_preco()),
                          "estoque": int(livro.get_estoque()),
                          "id_autor": int(livro.get_autor().get_id_autor())}})
        if r.matched_count == 0:
            raise ValueError("Livro não encontrado.")

    def contar_dependentes(self, id_livro):
        """Quantidade de pedidos (coleção filha) do livro."""
        with MongoQueries() as m:
            return m.db["pedidos"].count_documents({"id_livro": int(id_livro)})

    def excluir(self, id_livro, em_cascata=False):
        id_livro = int(id_livro)
        if self.contar_dependentes(id_livro) > 0 and not em_cascata:
            return False
        with MongoQueries() as m:
            if em_cascata:
                m.db["pedidos"].delete_many({"id_livro": id_livro})
            m.db[self.COLECAO].delete_one({"id_livro": id_livro})
        return True
