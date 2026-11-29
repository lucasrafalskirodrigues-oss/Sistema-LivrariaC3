"""Cria as tabelas (e opcionalmente os dados de exemplo) sem precisar do SQL Developer.

Uso (dentro da pasta src/):
    python3 criar_tabelas_e_dados.py                  # cria tabelas e sequences
    python3 criar_tabelas_e_dados.py --dados          # cria e insere dados de exemplo
    python3 criar_tabelas_e_dados.py --recriar --dados  # apaga tudo antes e recria
"""
import os
import sys

from conexion.oracle_queries import OracleQueries

PASTA_SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")


def ler_comandos(arquivo):
    """Lê um .sql, ignora comentários '--' e separa os comandos por ';'."""
    with open(os.path.join(PASTA_SCRIPTS, arquivo), encoding="utf-8") as f:
        linhas = [l for l in f.read().splitlines() if not l.strip().startswith("--")]
    return [c.strip() for c in "\n".join(linhas).split(";") if c.strip()]


def executar(arquivo, ignorar_erros=False):
    print(f"\n>>> {arquivo}")
    with OracleQueries() as db:
        for comando in ler_comandos(arquivo):
            resumo = " ".join(comando.split())[:70]
            try:
                db.execute(comando)
                print("  OK   " + resumo)
            except Exception as e:
                if not ignorar_erros:
                    raise
                print("  (ignorado) " + resumo + " -> " + str(e).splitlines()[0])
        db.commit()


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--recriar" in args:
        executar("dropar_tabelas.sql", ignorar_erros=True)
    executar("criar_tabelas.sql")
    if "--dados" in args:
        executar("dados_exemplo.sql")
    print("\nConcluído.")
