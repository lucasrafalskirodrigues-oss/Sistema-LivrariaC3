"""Módulo de conexão com o Oracle. Sem ORM: o SQL é montado como texto.

Configuração (variáveis de ambiente - todas opcionais, exceto credenciais):
  ORACLE_USER / ORACLE_PASSWORD  -> ou arquivo conexion/passphrase/authentication.oracle ("usuario,senha")
  ORACLE_HOST     (padrão: localhost)
  ORACLE_PORT     (padrão: 1521)
  ORACLE_SERVICE  (padrão: XEPDB1)  -> VM nova (container)
  ORACLE_SID      (ex.: XE)         -> VM antiga; se definido, tem prioridade sobre o service
  ORACLE_THICK=1  -> usa o Oracle Instant Client (necessário em bancos antigos, ex.: XE 11g)
  ORACLE_CLIENT_LIB -> pasta do Instant Client (se não estiver no LD_LIBRARY_PATH)
"""
import os

try:
    import oracledb as driver
    USANDO_ORACLEDB = True
except ImportError:  # alternativa: o mesmo driver usado no projeto de exemplo
    import cx_Oracle as driver
    USANDO_ORACLEDB = False

ARQUIVO_CREDENCIAIS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "passphrase", "authentication.oracle")
_thick_iniciado = False


def sql_str(valor):
    """Converte texto Python em literal SQL (escapa aspas simples)."""
    if valor is None or str(valor).strip() == "":
        return "NULL"
    return "'" + str(valor).replace("'", "''") + "'"


def _iniciar_thick():
    global _thick_iniciado
    if USANDO_ORACLEDB and not _thick_iniciado and os.getenv("ORACLE_THICK") == "1":
        lib = os.getenv("ORACLE_CLIENT_LIB")
        if lib:
            driver.init_oracle_client(lib_dir=lib)
        else:
            driver.init_oracle_client()
        _thick_iniciado = True


def _credenciais():
    user = os.getenv("ORACLE_USER")
    senha = os.getenv("ORACLE_PASSWORD")
    if (not user or not senha) and os.path.exists(ARQUIVO_CREDENCIAIS):
        with open(ARQUIVO_CREDENCIAIS, "r", encoding="utf-8") as f:
            u, s = f.read().strip().split(",", 1)
        user, senha = user or u.strip(), senha or s.strip()
    if not user or not senha:
        raise RuntimeError("Credenciais não configuradas: defina ORACLE_USER e ORACLE_PASSWORD "
                           "(veja o README).")
    return user, senha


class OracleQueries:
    def __init__(self):
        self.host = os.getenv("ORACLE_HOST", "localhost")
        self.port = int(os.getenv("ORACLE_PORT", "1521"))
        self.sid = os.getenv("ORACLE_SID")
        self.service = os.getenv("ORACLE_SERVICE", "XEPDB1")
        self.conn = None
        self.cur = None

    def _dsn(self):
        if self.sid:
            return driver.makedsn(self.host, self.port, sid=self.sid)
        return driver.makedsn(self.host, self.port, service_name=self.service)

    def connect(self):
        _iniciar_thick()
        user, senha = _credenciais()
        self.conn = driver.connect(user=user, password=senha, dsn=self._dsn())
        self.cur = self.conn.cursor()
        return self

    def close(self):
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()
        self.cur = self.conn = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc, tb):
        if exc_type and self.conn:
            self.conn.rollback()
        self.close()

    def execute(self, sql):
        """Executa INSERT/UPDATE/DELETE/DDL (sem commit explícito). Retorna linhas afetadas."""
        self.cur.execute(sql)
        return self.cur.rowcount

    def commit(self):
        self.conn.commit()

    def query(self, sql):
        """Executa SELECT. Retorna (colunas, linhas)."""
        self.cur.execute(sql)
        colunas = [c[0] for c in self.cur.description]
        return colunas, self.cur.fetchall()

    def scalar(self, sql):
        self.cur.execute(sql)
        linha = self.cur.fetchone()
        return linha[0] if linha else None
