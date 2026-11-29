"""Testes de integração contra um MongoDB REAL (sem mocks de banco).

Uso (a partir da raiz do projeto, com o MongoDB no ar):
    python3 -m unittest discover -s tests -v

Usa o banco 'livraria_teste' (definido abaixo) e o APAGA no início. Nunca aponte para o banco real.
O único stub é o do Oracle (classe OracleFalso): não há Oracle disponível em qualquer máquina,
então ele só valida a conversão de tipos e a gravação no Mongo, NÃO a conexão Oracle de verdade.
"""
import contextlib
import io
import os
import sys
import types
import unittest
from datetime import datetime
from decimal import Decimal

os.environ["MONGO_DB"] = "livraria_teste"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import createCollectionsAndData as mig  # noqa: E402
from conexion.mongo_queries import MongoQueries  # noqa: E402
from controller.controller_autor import ControllerAutor  # noqa: E402
from controller.controller_livro import ControllerLivro  # noqa: E402
from controller.controller_pedido import ControllerPedido  # noqa: E402
from model.autor import Autor  # noqa: E402
from model.livro import Livro  # noqa: E402
from model.pedido import Pedido  # noqa: E402
from pymongo.errors import DuplicateKeyError, WriteError  # noqa: E402
from reports.relatorios import Relatorios  # noqa: E402


def recarregar_exemplo():
    with contextlib.redirect_stdout(io.StringIO()), MongoQueries() as m:
        mig.criar_colecoes(m.db, recriar=True)
        mig.migrar(m.db, mig.carregar_exemplo())


class OracleFalso:
    """Imita o retorno do oracledb: colunas MAIÚSCULAS, NUMBER como Decimal/int, DATE como datetime."""
    TABELAS = {
        "autores": (["ID_AUTOR", "NOME", "NACIONALIDADE"],
                    [(Decimal(1), "Machado de Assis", "Brasileira"), (Decimal(2), "Autor Sem Nac.", None)]),
        "livros": (["ID_LIVRO", "TITULO", "GENERO", "PRECO", "ESTOQUE", "ID_AUTOR"],
                   [(1, "Dom Casmurro", "Romance", Decimal("39.90"), 15, 1)]),
        "pedidos": (["ID_PEDIDO", "ID_LIVRO", "CLIENTE", "QUANTIDADE", "DATA_PEDIDO"],
                    [(1, 1, "Ana", 2, datetime(2026, 10, 10, 14, 30))]),
    }

    def __enter__(self): return self
    def __exit__(self, *a): return False

    def query(self, sql):
        for nome, (cols, linhas) in self.TABELAS.items():
            if f"from {nome} " in sql:
                return cols, linhas
        raise AssertionError(sql)


class TestMongo(unittest.TestCase):
    @staticmethod
    def _integ(m):
        with contextlib.redirect_stdout(io.StringIO()):
            return mig.verificar_integridade(m.db)

    def setUp(self):
        recarregar_exemplo()

    # ---------- script de criação / migração ----------
    def test_conexao_e_colecoes(self):
        with MongoQueries() as m:
            self.assertEqual(sorted(m.db.list_collection_names()), ["autores", "livros", "pedidos"])
            self.assertEqual([m.db[c].count_documents({}) for c in mig.LIST_OF_COLLECTIONS], [4, 6, 4])

    def test_migracao_idempotente_e_preserva_dados(self):
        with MongoQueries() as m:
            m.db["autores"].update_one({"id_autor": 1}, {"$set": {"nacionalidade": "EDITADO"}})
            with contextlib.redirect_stdout(io.StringIO()):
                mig.migrar(m.db, mig.carregar_exemplo())  # roda de novo
            self.assertEqual(m.db["autores"].count_documents({}), 4)
            self.assertEqual(m.db["autores"].find_one({"id_autor": 1})["nacionalidade"], "EDITADO")
            self.assertEqual(self._integ(m), {"livros": 0, "pedidos": 0})

    def test_preservar_nao_apaga(self):
        with MongoQueries() as m:
            with contextlib.redirect_stdout(io.StringIO()):
                mig.criar_colecoes(m.db, recriar=False)
            self.assertEqual(m.db["livros"].count_documents({}), 6)

    def test_indice_unico_e_validador_do_banco(self):
        with MongoQueries() as m:
            with self.assertRaises(DuplicateKeyError):
                m.db["autores"].insert_one({"id_autor": 1, "nome": "Repetido"})
            with self.assertRaises(WriteError):  # preço 0
                m.db["livros"].insert_one({"id_livro": 99, "titulo": "x", "genero": "g",
                                           "preco": 0, "estoque": 1, "id_autor": 1})
            with self.assertRaises(WriteError):  # estoque negativo
                m.db["livros"].insert_one({"id_livro": 99, "titulo": "x", "genero": "g",
                                           "preco": 1.5, "estoque": -1, "id_autor": 1})
            with self.assertRaises(WriteError):  # quantidade 0
                m.db["pedidos"].insert_one({"id_pedido": 99, "id_livro": 1, "cliente": "c",
                                            "quantidade": 0, "data_pedido": datetime.now()})

    def test_migracao_oracle_com_stub(self):
        import conexion
        falso = types.ModuleType("conexion.oracle_queries")
        falso.OracleQueries = OracleFalso
        sys.modules["conexion.oracle_queries"] = falso
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                dados = mig.extrair_do_oracle()
        finally:
            del sys.modules["conexion.oracle_queries"]
        self.assertIsInstance(dados["autores"][0]["id_autor"], int)
        self.assertIsInstance(dados["livros"][0]["preco"], float)
        with contextlib.redirect_stdout(io.StringIO()), MongoQueries() as m:
            mig.criar_colecoes(m.db, recriar=True)
            mig.migrar(m.db, dados)
            mig.migrar(m.db, dados)  # 2ª vez: não duplica
            self.assertEqual([m.db[c].count_documents({}) for c in mig.LIST_OF_COLLECTIONS], [2, 1, 1])
            self.assertIsNone(m.db["autores"].find_one({"id_autor": 2})["nacionalidade"])
            self.assertIsInstance(m.db["pedidos"].find_one({})["data_pedido"], datetime)

    # ---------- inserção e validações ----------
    def test_inserir_autor_livro_pedido(self):
        a = ControllerAutor().inserir(Autor(nome="Novo Autor", nacionalidade="X"))
        self.assertEqual(a.get_id_autor(), 5)
        l = ControllerLivro().inserir(Livro(titulo="Novo", genero="Poesia", preco=10.5, estoque=3, autor=a))
        self.assertEqual(l.get_id_livro(), 7)
        p = ControllerPedido().inserir(Pedido(livro=l, cliente="Zé", quantidade=2, data_pedido="01/11/2026"))
        self.assertEqual(p.get_id_pedido(), 5)
        buscado = ControllerPedido().buscar(5)
        self.assertEqual(buscado.get_livro().get_autor().get_nome(), "Novo Autor")
        self.assertEqual(buscado.get_data_pedido(), "01/11/2026")

    def test_bloqueios(self):
        ca, cl, cp = ControllerAutor(), ControllerLivro(), ControllerPedido()
        autor = ca.buscar(1)
        livro = cl.buscar(1)
        casos = [
            (ca.inserir, Autor(nome="  ")),
            (ca.inserir, Autor(nome="machado de assis")),  # duplicado (sem diferenciar caixa)
            (cl.inserir, Livro(titulo="", genero="g", preco=1, estoque=1, autor=autor)),
            (cl.inserir, Livro(titulo="t", genero="", preco=1, estoque=1, autor=autor)),
            (cl.inserir, Livro(titulo="t", genero="g", preco=0, estoque=1, autor=autor)),
            (cl.inserir, Livro(titulo="t", genero="g", preco=-3, estoque=1, autor=autor)),
            (cl.inserir, Livro(titulo="t", genero="g", preco=1, estoque=-1, autor=autor)),
            (cl.inserir, Livro(titulo="t", genero="g", preco=1, estoque=1, autor=Autor(999, "Fantasma"))),
            (cl.inserir, Livro(titulo="dom casmurro", genero="g", preco=1, estoque=1, autor=autor)),
            (cp.inserir, Pedido(livro=livro, cliente="", quantidade=1)),
            (cp.inserir, Pedido(livro=livro, cliente="c", quantidade=0)),
            (cp.inserir, Pedido(livro=livro, cliente="c", quantidade=-2)),
            (cp.inserir, Pedido(livro=Livro(id_livro=999), cliente="c", quantidade=1)),
            (cp.inserir, Pedido(livro=livro, cliente="c", quantidade=1, data_pedido="31/02/2026")),
        ]
        for i, (fn, obj) in enumerate(casos):
            with self.assertRaises(ValueError, msg=f"caso {i} deveria ser bloqueado"):
                fn(obj)
        with MongoQueries() as m:  # nada foi gravado
            self.assertEqual([m.db[c].count_documents({}) for c in mig.LIST_OF_COLLECTIONS], [4, 6, 4])

    # ---------- atualização ----------
    def test_atualizar(self):
        cl = ControllerLivro()
        l = cl.buscar(2)
        l.set_preco(55.5); l.set_estoque(0); l.set_autor(ControllerAutor().buscar(3))
        cl.atualizar(l)
        novo = cl.buscar(2)
        self.assertEqual((novo.get_preco(), novo.get_estoque(), novo.get_autor().get_nome()),
                         (55.5, 0, "Clarice Lispector"))
        l.set_preco(0)
        with self.assertRaises(ValueError):
            cl.atualizar(l)
        l.set_preco(5); l.set_autor(Autor(999, "x"))
        with self.assertRaises(ValueError):  # relacionamento inválido
            cl.atualizar(l)
        # manter o próprio nome/título não conta como duplicado
        a = ControllerAutor().buscar(1); a.set_nacionalidade("Brasil")
        ControllerAutor().atualizar(a)
        # atualizar pedido
        p = ControllerPedido().buscar(1); p.set_quantidade(9); p.set_data_pedido("05/05/2026")
        ControllerPedido().atualizar(p)
        self.assertEqual(ControllerPedido().buscar(1).get_quantidade(), 9)
        p.set_quantidade(0)
        with self.assertRaises(ValueError):
            ControllerPedido().atualizar(p)

    # ---------- exclusão ----------
    def test_exclusao_com_dependentes_e_cascata(self):
        ca, cl, cp = ControllerAutor(), ControllerLivro(), ControllerPedido()
        self.assertEqual(ca.contar_dependentes(2), 2)
        self.assertFalse(ca.excluir(2))              # bloqueado sem cascata
        self.assertTrue(ca.existe(2))
        self.assertEqual(cl.contar_dependentes(3), 1)
        self.assertFalse(cl.excluir(3))              # livro com pedido
        self.assertTrue(cl.excluir(6))               # livro sem pedido
        self.assertFalse(cl.existe(6))
        self.assertTrue(ca.excluir(2, em_cascata=True))  # Orwell: livros 3 e 4, pedidos 2 e 3
        with MongoQueries() as m:
            self.assertEqual([m.db[c].count_documents({}) for c in mig.LIST_OF_COLLECTIONS], [3, 3, 2])
            self.assertEqual(self._integ(m), {"livros": 0, "pedidos": 0})
        self.assertTrue(cl.excluir(1, em_cascata=True))
        self.assertFalse(cp.existe(1))
        self.assertTrue(cp.excluir(4))

    # ---------- relatórios ($group / $lookup) com valores calculados à mão ----------
    def test_relatorios(self):
        r = Relatorios()
        _, g = r.dados_vendas_por_genero()
        self.assertEqual(g, [("Romance", 2, 3, 114.70), ("Fábula", 1, 3, 89.70),
                             ("Ficção Científica", 1, 1, 49.90)])
        _, a = r.dados_vendas_por_autor()
        self.assertEqual(a, [("George Orwell", 2, 4, 139.60), ("Machado de Assis", 2, 2, 79.80),
                             ("Clarice Lispector", 1, 1, 34.90), ("Frans Kafka", 1, 0, 0.0)])
        _, p = r.dados_pedidos_detalhados()
        self.assertEqual(p, [(1, "10/10/2026", "Ana Souza", "Dom Casmurro", "Machado de Assis", 2, 79.80),
                             (2, "12/10/2026", "Bruno Lima", "1984", "George Orwell", 1, 49.90),
                             (3, "15/10/2026", "Carla Dias", "A Revolução dos Bichos", "George Orwell", 3, 89.70),
                             (4, "20/10/2026", "Diego Alves", "A Hora da Estrela", "Clarice Lispector", 1, 34.90)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
