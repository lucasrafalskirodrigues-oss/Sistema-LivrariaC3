from conexion.mongo_queries import MongoQueries
from utils.config import TABELAS


class SplashScreen:
    LARGURA = 50

    def __init__(self):
        self.nome_sistema = "SISTEMA DE LIVRARIA"
        self.componentes = ["Lucas Rafalski Rodrigues", "Otávio Lopes de Souza Rafalski", "Emmanuel Gonçalves de Freitas"]
        self.disciplina = "BANCO DE DADOS"
        self.semestre = "2026/2"
        self.professor = "HOWARD ROATTI"

    def contar_registros(self):
        """Executa db.<coleção>.countDocuments({}) em cada coleção."""
        with MongoQueries() as m:
            return {colecao: m.db[colecao].count_documents({}) for colecao in TABELAS}

    def _linha(self, texto="", centro=False):
        corpo = texto.center(self.LARGURA - 4) if centro else texto.ljust(self.LARGURA - 4)
        return "# " + corpo + " #"

    def exibir(self):
        try:
            totais = self.contar_registros()
            erro = None
        except Exception as e:  # MongoDB fora do ar, credenciais erradas etc.
            totais, erro = {}, str(e).splitlines()[0]

        borda = "#" * self.LARGURA
        print(borda)
        print(self._linha(self.nome_sistema, centro=True))
        print(self._linha())
        print(self._linha("TOTAL DE REGISTROS EXISTENTES"))
        if erro:
            print(self._linha("  Não foi possível consultar o banco:"))
            print(self._linha("  " + erro[:self.LARGURA - 10]))
            print(self._linha("  Verifique o MongoDB e a configuração."))
        else:
            for i, t in enumerate(TABELAS, start=1):
                print(self._linha(f"  {i} - {t.upper()}:".ljust(22) + str(totais[t])))
        print(self._linha())
        print(self._linha("CRIADO POR: " + self.componentes[0]))
        for nome in self.componentes[1:]:
            print(self._linha(" " * 12 + nome))
        print(self._linha())
        print(self._linha("DISCIPLINA: " + self.disciplina))
        print(self._linha(" " * 12 + self.semestre))
        print(self._linha("PROFESSOR: " + self.professor))
        print(borda)
