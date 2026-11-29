from pymongo.errors import DuplicateKeyError

from conexion.mongo_queries import MongoQueries
from model.autor import Autor

# Comparação sem diferenciar maiúsculas/minúsculas (equivalente ao UPPER() do SQL)
COLLATION_CI = {"locale": "pt", "strength": 2}


class ControllerAutor:
    COLECAO = "autores"

    # ---------- consultas ----------
    def existe(self, id_autor):
        with MongoQueries() as m:
            return m.db[self.COLECAO].count_documents({"id_autor": int(id_autor)}, limit=1) > 0

    def existe_nome(self, nome, ignorar_id=None):
        """Evita autores duplicados (integridade de entidade)."""
        filtro = {"nome": nome}
        if ignorar_id is not None:
            filtro["id_autor"] = {"$ne": int(ignorar_id)}
        with MongoQueries() as m:
            return m.db[self.COLECAO].count_documents(filtro, collation=COLLATION_CI, limit=1) > 0

    def buscar(self, id_autor):
        with MongoQueries() as m:
            d = m.db[self.COLECAO].find_one({"id_autor": int(id_autor)})
        return Autor(d["id_autor"], d["nome"], d.get("nacionalidade")) if d else None

    def listar(self):
        """Retorna (colunas, linhas) para exibição em tabela."""
        with MongoQueries() as m:
            docs = m.db[self.COLECAO].find({}, {"_id": 0}).sort("id_autor", 1)
            linhas = [(d["id_autor"], d["nome"], d.get("nacionalidade")) for d in docs]
        return ["id_autor", "nome", "nacionalidade"], linhas

    # ---------- validação ----------
    def _validar(self, autor, ignorar_id=None):
        nome = (autor.get_nome() or "").strip()
        if not nome:
            raise ValueError("O nome do autor é obrigatório.")
        if self.existe_nome(nome, ignorar_id):
            raise ValueError("Já existe um autor com esse nome.")

    # ---------- escrita ----------
    def inserir(self, autor):
        self._validar(autor)
        for _ in range(3):  # o índice único é a última barreira contra IDs repetidos
            with MongoQueries() as m:
                col = m.db[self.COLECAO]
                ultimo = col.find_one({}, {"id_autor": 1}, sort=[("id_autor", -1)])
                novo_id = (ultimo["id_autor"] if ultimo else 0) + 1
                try:
                    col.insert_one({"id_autor": novo_id, "nome": autor.get_nome().strip(),
                                    "nacionalidade": autor.get_nacionalidade()})
                except DuplicateKeyError:
                    continue
            autor.set_id_autor(novo_id)
            return autor
        raise ValueError("Não foi possível gerar um identificador único. Tente novamente.")

    def atualizar(self, autor):
        self._validar(autor, ignorar_id=autor.get_id_autor())
        with MongoQueries() as m:
            r = m.db[self.COLECAO].update_one(
                {"id_autor": int(autor.get_id_autor())},
                {"$set": {"nome": autor.get_nome().strip(),
                          "nacionalidade": autor.get_nacionalidade()}})
        if r.matched_count == 0:
            raise ValueError("Autor não encontrado.")

    def contar_dependentes(self, id_autor):
        """Quantidade de livros (coleção filha) do autor."""
        with MongoQueries() as m:
            return m.db["livros"].count_documents({"id_autor": int(id_autor)})

    def excluir(self, id_autor, em_cascata=False):
        """Retorna False se houver filhos e em_cascata for False.
        Em cascata: apaga primeiro os pedidos, depois os livros e por fim o autor."""
        id_autor = int(id_autor)
        if self.contar_dependentes(id_autor) > 0 and not em_cascata:
            return False
        with MongoQueries() as m:
            if em_cascata:
                ids_livros = m.db["livros"].distinct("id_livro", {"id_autor": id_autor})
                m.db["pedidos"].delete_many({"id_livro": {"$in": ids_livros}})
                m.db["livros"].delete_many({"id_autor": id_autor})
            m.db[self.COLECAO].delete_one({"id_autor": id_autor})
        return True
