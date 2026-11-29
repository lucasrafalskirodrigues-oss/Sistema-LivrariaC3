"""Gera docs/Diagrama_Livraria_MongoDB.png e .pdf (diagrama relacional do Sistema de Livraria).
Uso: python3 docs/gerar_diagrama.py   (requer matplotlib; não é necessário para rodar o sistema)"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, RH, HH = 74, 80, 4.6, 5.4   # largura da caixa, altura da figura, altura da linha, do cabeçalho

TABELAS = {
    "AUTORES": ("#7E57C2", 3, 76, "coleção: autores", [
        ("PK", "id_autor", "NUMBER(10)", "int", "NOT NULL, único"),
        ("", "nome", "VARCHAR2(100)", "string", "NOT NULL"),
        ("", "nacionalidade", "VARCHAR2(50)", "string | null", "opcional")]),
    "LIVROS": ("#00897B", 92, 76, "coleção: livros", [
        ("PK", "id_livro", "NUMBER(10)", "int", "NOT NULL, único"),
        ("", "titulo", "VARCHAR2(150)", "string", "NOT NULL"),
        ("", "genero", "VARCHAR2(50)", "string", "NOT NULL"),
        ("", "preco", "NUMBER(10,2)", "double", "NOT NULL, > 0"),
        ("", "estoque", "NUMBER(6)", "int", "NOT NULL, >= 0"),
        ("FK", "id_autor", "NUMBER(10)", "int", "NOT NULL")]),
    "PEDIDOS": ("#EF6C00", 181, 76, "coleção: pedidos", [
        ("PK", "id_pedido", "NUMBER(10)", "int", "NOT NULL, único"),
        ("FK", "id_livro", "NUMBER(10)", "int", "NOT NULL"),
        ("", "cliente", "VARCHAR2(100)", "string", "NOT NULL"),
        ("", "quantidade", "NUMBER(4)", "int", "NOT NULL, > 0"),
        ("", "data_pedido", "DATE", "date", "NOT NULL (hoje)")]),
}
fig, ax = plt.subplots(figsize=(25.6, 6.5))
ax.set_xlim(0, 260); ax.set_ylim(14, 78); ax.set_aspect("equal"); ax.axis("off")
ax.text(130, 76, "Diagrama Relacional - Sistema de Livraria (migração Oracle → MongoDB)",
        ha="center", va="center", fontsize=19, fontweight="bold")
ax.text(130, 72.2, "Esquema relacional da versão C2 (Oracle); no MongoDB cada tabela vira uma coleção de mesmo nome",
        ha="center", va="center", fontsize=10.5, color="#555")

linhas_y = {}   # (tabela, campo) -> (x_esq, x_dir, y_centro)
TOPO = 64
for nome, (cor, x, w, sub, campos) in TABELAS.items():
    h = HH + RH * len(campos)
    ax.add_patch(Rectangle((x, TOPO - h), w, h, fc="white", ec=cor, lw=2.2))
    ax.add_patch(Rectangle((x, TOPO - HH), w, HH, fc=cor, ec=cor))
    ax.text(x + w / 2, TOPO - HH / 2 + 0.6, nome, ha="center", va="center", color="white",
            fontsize=14, fontweight="bold")
    ax.text(x + w / 2, TOPO - HH / 2 - 1.5, "", fontsize=1)
    for i, (k, campo, tipo, bson, restr) in enumerate(campos):
        yt = TOPO - HH - RH * i
        yc = yt - RH / 2
        if i % 2 == 1:
            ax.add_patch(Rectangle((x + 0.15, yt - RH), w - 0.3, RH, fc="#FAFAFA", ec="none"))
        ax.plot([x, x + w], [yt - RH, yt - RH], color="#DDD", lw=0.8)
        ax.text(x + 2, yc, k, va="center", fontsize=10.5, fontweight="bold",
                color="#C62828" if k == "PK" else "#1565C0")
        ax.text(x + 8, yc, campo, va="center", fontsize=11, fontweight="bold" if k else "normal")
        ax.text(x + 25, yc, tipo, va="center", fontsize=8.8, color="#444")
        ax.text(x + 41, yc, bson, va="center", fontsize=8.8, color="#2E7D32")
        ax.text(x + 53, yc, restr, va="center", fontsize=8.8, color="#444")
        linhas_y[(nome, campo)] = (x, x + w, yc)
    ax.text(x + w / 2, TOPO - h - 3.2, sub, ha="center", fontsize=9, color=cor, style="italic")
# cabeçalho das colunas
for nome, (cor, x, w, sub, campos) in TABELAS.items():
    for dx, t in ((25, "tipo (SQL)"), (41, "tipo (BSON)"), (53, "restrição")):
        ax.text(x + dx, TOPO + 1.4, t, fontsize=7.8, color="#777", va="bottom")


def um(x, y):      # "exatamente um": traço duplo
    for dx in (2.0, 3.6):
        ax.plot([x + dx, x + dx], [y - 1.4, y + 1.4], color="#333", lw=1.8)


def muitos(x, y):  # "zero ou muitos": pé de galinha + círculo (x = borda esquerda da caixa)
    ax.plot([x - 3.2, x], [y, y], color="#333", lw=1.8)
    ax.plot([x - 3.2, x], [y, y + 1.8], color="#333", lw=1.8)
    ax.plot([x - 3.2, x], [y, y - 1.8], color="#333", lw=1.8)
    ax.add_patch(Circle((x - 4.6, y), 1.25, fc="white", ec="#333", lw=1.8, zorder=3))


def relacao(pai, campo_pai, filho, campo_filho, rotulo):
    _, xd, yp = linhas_y[(pai, campo_pai)]
    xe, _, yf = linhas_y[(filho, campo_filho)]
    xm = (xd + xe) / 2
    ax.plot([xd, xm, xm, xe - 4.6 - 1.25], [yp, yp, yf, yf], color="#333", lw=1.8)
    um(xd, yp); muitos(xe, yf)
    ax.text(xd + 1.8, yp + 2.2, "1", fontsize=11, fontweight="bold", color="#333")
    ax.text(xe - 6.5, yf + 2.6, "N", fontsize=11, fontweight="bold", color="#333")
    ax.text(xm, max(yp, yf) + 4.5 if abs(yp - yf) < 1 else yp + 5.2, rotulo, ha="center",
            fontsize=10.5, style="italic", color="#333")


relacao("AUTORES", "id_autor", "LIVROS", "id_autor", "escreve")
relacao("LIVROS", "id_livro", "PEDIDOS", "id_livro", "é pedido em")
ax.text(130, 19.5, "PK = chave primária     FK = chave estrangeira     1 = exatamente um     N = zero ou muitos (pé de galinha)"
        "     Verde = tipo BSON no MongoDB", ha="center", fontsize=10, color="#555")
ax.text(130, 16.2, "No MongoDB a integridade referencial (FK) e as regras de negócio são garantidas pela aplicação; "
        "índices únicos em id_autor, id_livro e id_pedido.", ha="center", fontsize=9, color="#777")
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(AQUI, f"Diagrama_Livraria_MongoDB.{ext}"), dpi=130, bbox_inches="tight", facecolor="white")
print("ok")
