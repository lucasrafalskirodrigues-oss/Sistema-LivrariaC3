"""Módulo de conexão com o MongoDB (somente PyMongo como driver; sem ORM/ODM).

Configuração por variáveis de ambiente (todas opcionais):
  MONGO_URI          -> URI completa (ex.: mongodb://usuario:senha@localhost:27017/); tem prioridade
  MONGO_HOST         (padrão: localhost)
  MONGO_PORT         (padrão: 27017)
  MONGO_DB           (padrão: labdatabase)
  MONGO_USER / MONGO_PASSWORD -> ou arquivo conexion/passphrase/authentication.mongo ("usuario,senha")
  MONGO_AUTH_SOURCE  (opcional; padrão do MongoDB: admin)
  MONGO_TIMEOUT_MS   (padrão: 5000)
Se não houver usuário/senha, a conexão é feita sem autenticação (MongoDB local de testes).
"""
import os
from urllib.parse import quote_plus

import pymongo

ARQUIVO_CREDENCIAIS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "passphrase", "authentication.mongo")


class MongoQueries:
    def __init__(self):
        self.uri = os.getenv("MONGO_URI")
        self.host = os.getenv("MONGO_HOST", "localhost")
        self.port = int(os.getenv("MONGO_PORT", "27017"))
        self.nome_banco = os.getenv("MONGO_DB", "labdatabase")
        self.auth_source = os.getenv("MONGO_AUTH_SOURCE")
        self.timeout_ms = int(os.getenv("MONGO_TIMEOUT_MS", "5000"))
        self.mongo_client = None
        self.db = None

    @staticmethod
    def _credenciais():
        user, senha = os.getenv("MONGO_USER"), os.getenv("MONGO_PASSWORD")
        if (not user or not senha) and os.path.exists(ARQUIVO_CREDENCIAIS):
            with open(ARQUIVO_CREDENCIAIS, "r", encoding="utf-8") as f:
                u, s = f.read().strip().split(",", 1)
            user, senha = user or u.strip(), senha or s.strip()
        return (user, senha) if user and senha else (None, None)

    def _montar_uri(self):
        if self.uri:
            return self.uri
        user, senha = self._credenciais()
        login = f"{quote_plus(user)}:{quote_plus(senha)}@" if user else ""
        uri = f"mongodb://{login}{self.host}:{self.port}/"
        if user and self.auth_source:
            uri += f"?authSource={self.auth_source}"
        return uri

    def connect(self):
        """Abre a conexão e confirma que o servidor responde (falha cedo, com erro claro)."""
        self.mongo_client = pymongo.MongoClient(self._montar_uri(),
                                                serverSelectionTimeoutMS=self.timeout_ms)
        try:
            self.mongo_client.admin.command("ping")
        except Exception:
            self.close()
            raise
        self.db = self.mongo_client[self.nome_banco]
        return self

    def close(self):
        if self.mongo_client is not None:
            self.mongo_client.close()
        self.mongo_client = None
        self.db = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def __del__(self):
        self.close()
