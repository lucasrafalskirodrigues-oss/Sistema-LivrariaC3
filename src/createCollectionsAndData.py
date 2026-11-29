"""Cria as coleções do MongoDB e migra os dados do Oracle (projeto C2) para elas.

Fluxo (conforme o edital, item 4):
  1. conecta ao Oracle e consulta as tabelas autores, livros e pedidos;
  2. conecta ao MongoDB;
  3. cria as coleções com o mesmo nome das tabelas (com validação de esquema e índices únicos);
  4. grava os registros lidos como documentos, preservando IDs e relacionamentos.

Uso (dentro da pasta src/):
  python3 createCollectionsAndData.py                  # preserva dados; migra só o que ainda não existe
  python3 createCollectionsAndData.py --recriar        # APAGA e recria as coleções (pede confirmação)
  python3 createCollectionsAndData.py --recriar --sim  # idem, sem pedir confirmação
  python3 createCollectionsAndData.py --sem-oracle     # só cria coleções/índices (não migra)
  python3 createCollectionsAndData.py --dados-exemplo  # carrega scripts/dados_exemplo.json (NÃO é migração)

A migração é idempotente: cada documento é gravado com upsert + $setOnInsert, usando o
identificador (id_autor/id_livro/id_pedido) como chave. Rodar de novo não duplica nem sobrescreve.
"""
import argparse
import json
import os
import sys
from datetime import datetime
from decimal import Decimal

from pymongo import ASCENDING, UpdateOne
from pymongo.errors import PyMongoError

from conexion.mongo_queries import MongoQueries

LIST_OF_COLLECTIONS = ["autores", "livros", "pedidos"]  # ordem: pais antes dos filhos
CHAVES = {"autores": "id_autor", "livros": "id_livro", "pedidos": "id_pedido"}
ARQUIVO_EXEMPLO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "scripts", "dados_exemplo.json")

# Consultas executadas no Oracle (colunas em ordem fixa)
SQL_ORACLE = {
    "autores": "select id_autor, nome, nacionalidade from autores order by id_autor",
    "livros": "select id_livro, titulo, genero, preco, estoque, id_autor from livros order by id_livro",
    "pedidos": "select id_pedido, id_livro, cliente, quantidade, data_pedido from pedidos order by id_pedido",
}

# Validação de esquema no próprio MongoDB (equivale às constraints NOT NULL/CHECK do Oracle)
NUM_INT = ["int", "long"]
VALIDADORES = {
    "autores": {"$jsonSchema": {
        "bsonType": "object", "required": ["id_autor", "nome"],
        "properties": {"id_autor": {"bsonType": NUM_INT, "minimum": 1},
                       "nome": {"bsonType": "string", "minLength": 1},
                       "nacionalidade": {"bsonType": ["string", "null"]}}}},
    "livros": {"$jsonSchema": {
        "bsonType": "object", "required": ["id_livro", "titulo", "genero", "preco", "estoque", "id_autor"],
        "properties": {"id_livro": {"bsonType": NUM_INT, "minimum": 1},
                       "titulo": {"bsonType": "string", "minLength": 1},
                       "genero": {"bsonType": "string", "minLength": 1},
                       "preco": {"bsonType": "number", "minimum": 0, "exclusiveMinimum": True},
                       "estoque": {"bsonType": NUM_INT, "minimum": 0},
                       "id_autor": {"bsonType": NUM_INT, "minimum": 1}}}},
    "pedidos": {"$jsonSchema": {
        "bsonType": "object", "required": ["id_pedido", "id_livro", "cliente", "quantidade", "data_pedido"],
        "properties": {"id_pedido": {"bsonType": NUM_INT, "minimum": 1},
                       "id_livro": {"bsonType": NUM_INT, "minimum": 1},
                       "cliente": {"bsonType": "string", "minLength": 1},
                       "quantidade": {"bsonType": NUM_INT, "minimum": 1},
                       "data_pedido": {"bsonType": "date"}}}},
}


# ----------------------------------------------------------------------------
# Conversão Oracle -> documento
# ----------------------------------------------------------------------------
def converter_documento(colecao, doc):
    """Normaliza tipos (Decimal/float do Oracle -> int/float; texto/DATE -> datetime)."""
    d = dict(doc)
    for campo in ("id_autor", "id_livro", "id_pedido", "estoque", "quantidade"):
        if campo in d and d[campo] is not None:
            d[campo] = int(d[campo])
    if "preco" in d:
        d["preco"] = round(float(d["preco"]), 2)
    if "data_pedido" in d and isinstance(d["data_pedido"], str):
        d["data_pedido"] = datetime.strptime(d["data_pedido"][:10], "%Y-%m-%d")
    if "nacionalidade" in d and isinstance(d["nacionalidade"], str) and not d["nacionalidade"].strip():
        d["nacionalidade"] = None
    return d


def extrair_do_oracle():
    """Lê as três tabelas no Oracle. Qualquer erro (driver, credenciais, rede) é propagado."""
    from conexion.oracle_queries import OracleQueries  # import tardio: o app não exige o Oracle
    dados = {}
    with OracleQueries() as ora:
        for colecao in LIST_OF_COLLECTIONS:
            colunas, linhas = ora.query(SQL_ORACLE[colecao])
            nomes = [c.lower() for c in colunas]
            dados[colecao] = [converter_documento(colecao, dict(zip(nomes, l))) for l in linhas]
            print(f"  Oracle: {len(linhas)} registro(s) lido(s) de {colecao}")
    return dados


def carregar_exemplo():
    with open(ARQUIVO_EXEMPLO, encoding="utf-8") as f:
        bruto = json.load(f)
    return {c: [converter_documento(c, d) for d in bruto[c]] for c in LIST_OF_COLLECTIONS}


# ----------------------------------------------------------------------------
# MongoDB: coleções, índices, migração
# ----------------------------------------------------------------------------
def criar_indices(db):
    for colecao, chave in CHAVES.items():
        db[colecao].create_index([(chave, ASCENDING)], unique=True, name=f"uk_{colecao}_{chave}")
    db["livros"].create_index([("id_autor", ASCENDING)], name="ix_livros_id_autor")
    db["pedidos"].create_index([("id_livro", ASCENDING)], name="ix_pedidos_id_livro")
    print("  Índices únicos garantidos: id_autor, id_livro, id_pedido")


def criar_colecoes(db, recriar=False):
    """recriar=True apaga e cria de novo; False preserva o que já existe."""
    existentes = db.list_collection_names()
    for colecao in LIST_OF_COLLECTIONS:
        if colecao in existentes:
            if not recriar:
                print(f"  Coleção '{colecao}' já existe: preservada ({db[colecao].count_documents({})} documento(s))")
                continue
            db.drop_collection(colecao)
            print(f"  Coleção '{colecao}' apagada")
        db.create_collection(colecao, validator=VALIDADORES[colecao], validationAction="error")
        print(f"  Coleção '{colecao}' criada")
    criar_indices(db)


def migrar(db, dados):
    """Grava os documentos sem duplicar: só insere se o identificador ainda não existe."""
    for colecao in LIST_OF_COLLECTIONS:
        chave = CHAVES[colecao]
        docs = dados[colecao]
        if not docs:
            print(f"  {colecao}: nenhum documento para migrar")
            continue
        ops = [UpdateOne({chave: d[chave]}, {"$setOnInsert": d}, upsert=True) for d in docs]
        r = db[colecao].bulk_write(ops, ordered=True)
        inseridos = r.upserted_count
        print(f"  {colecao}: {len(docs)} lido(s) | {inseridos} inserido(s) | "
              f"{len(docs) - inseridos} já existente(s) | total na coleção: {db[colecao].count_documents({})}")


def verificar_integridade(db):
    """Procura filhos sem pai (via $lookup). Deve ser 0 se as FKs do Oracle foram respeitadas."""
    orfaos = {}
    for filho, pai, fk, chave_pai in [("livros", "autores", "id_autor", "id_autor"),
                                      ("pedidos", "livros", "id_livro", "id_livro")]:
        pipeline = [{"$lookup": {"from": pai, "localField": fk, "foreignField": chave_pai, "as": "pai"}},
                    {"$match": {"pai": {"$size": 0}}}, {"$count": "total"}]
        r = list(db[filho].aggregate(pipeline))
        orfaos[filho] = r[0]["total"] if r else 0
    print(f"  Integridade referencial: livros sem autor = {orfaos['livros']} | "
          f"pedidos sem livro = {orfaos['pedidos']}")
    return orfaos


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Cria coleções no MongoDB e migra dados do Oracle.")
    ap.add_argument("--recriar", action="store_true", help="apaga e recria as coleções")
    ap.add_argument("--sim", action="store_true", help="não pedir confirmação do --recriar")
    ap.add_argument("--sem-oracle", action="store_true", help="só cria coleções e índices")
    ap.add_argument("--dados-exemplo", action="store_true",
                    help="usa scripts/dados_exemplo.json em vez do Oracle (NÃO é migração)")
    a = ap.parse_args()

    print("=" * 60)
    print("CRIAÇÃO DAS COLEÇÕES E MIGRAÇÃO ORACLE -> MONGODB".center(60))
    print("=" * 60)

    dados = None
    if a.dados_exemplo:
        print("\n[1/3] Origem: scripts/dados_exemplo.json (dados de exemplo, sem Oracle)")
        dados = carregar_exemplo()
    elif not a.sem_oracle:
        # Lê o Oracle ANTES de tocar no MongoDB: se falhar, nada é apagado.
        print("\n[1/3] Lendo dados do Oracle...")
        try:
            dados = extrair_do_oracle()
        except Exception as e:
            print(f"\n  ERRO ao ler o Oracle: {e}")
            print("  MIGRAÇÃO NÃO REALIZADA. Nenhuma alteração foi feita no MongoDB.")
            print("  Veja a seção 'Migração Oracle -> MongoDB' do README (variáveis ORACLE_*).")
            return 2
    else:
        print("\n[1/3] --sem-oracle: nenhum dado será migrado")

    if a.recriar and not a.sim:
        r = input("\n  Isso APAGA as coleções autores, livros e pedidos. Digite SIM para continuar: ")
        if r.strip().upper() != "SIM":
            print("  Operação cancelada. Nada foi alterado.")
            return 1

    try:
        with MongoQueries() as m:
            print(f"\n[2/3] Criando coleções no MongoDB (banco '{m.nome_banco}')...")
            criar_colecoes(m.db, recriar=a.recriar)
            if dados is not None:
                print("\n[3/3] Gravando documentos...")
                migrar(m.db, dados)
                orfaos = verificar_integridade(m.db)
            else:
                print("\n[3/3] Sem dados para gravar.")
                orfaos = {}
            print("\n  Totais atuais: " + " | ".join(
                f"{c}: {m.db[c].count_documents({})}" for c in LIST_OF_COLLECTIONS))
    except PyMongoError as e:
        print(f"\n  ERRO no MongoDB: {e}")
        return 3

    if dados is not None and any(orfaos.values()):
        print("\n  CONCLUÍDO COM AVISOS: há documentos sem pai (veja acima).")
        return 4
    if a.dados_exemplo:
        print("\n  Concluído: dados de EXEMPLO carregados (não houve migração do Oracle).")
    elif dados is None:
        print("\n  Concluído: coleções e índices criados (nenhum dado migrado).")
    else:
        print("\n  Migração Oracle -> MongoDB concluída.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
