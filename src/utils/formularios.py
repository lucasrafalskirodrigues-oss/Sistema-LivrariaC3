"""Formulários de entrada: coletam dados do usuário e devolvem objetos do model."""
from controller.controller_autor import ControllerAutor
from controller.controller_livro import ControllerLivro
from model.autor import Autor
from model.livro import Livro
from model.pedido import Pedido
from reports.relatorios import Relatorios
from utils.entrada import ler_texto, ler_inteiro, ler_decimal, ler_data


def form_autor(atual: Autor = None):
    a = Autor(atual.get_id_autor() if atual else None)
    a.set_nome(ler_texto("Nome", atual=atual.get_nome() if atual else None, tamanho_max=100))
    a.set_nacionalidade(ler_texto("Nacionalidade (opcional)", obrigatorio=False,
                                  atual=atual.get_nacionalidade() if atual else None, tamanho_max=50))
    return a


def _escolher_autor(atual_id=None):
    ctrl = ControllerAutor()
    print("\nAutores cadastrados:")
    Relatorios().tabela(*ctrl.listar())
    while True:
        id_autor = ler_inteiro("ID do autor", minimo=1, atual=atual_id)
        autor = ctrl.buscar(id_autor)
        if autor:
            return autor
        print("  Autor não encontrado.")


def form_livro(atual: Livro = None):
    l = Livro(atual.get_id_livro() if atual else None)
    l.set_titulo(ler_texto("Título", atual=atual.get_titulo() if atual else None, tamanho_max=150))
    l.set_genero(ler_texto("Gênero", atual=atual.get_genero() if atual else None, tamanho_max=50))
    l.set_preco(ler_decimal("Preço (R$)", atual=atual.get_preco() if atual else None))
    l.set_estoque(ler_inteiro("Estoque", minimo=0, atual=atual.get_estoque() if atual else None))
    l.set_autor(_escolher_autor(atual.get_autor().get_id_autor() if atual else None))
    return l


def _escolher_livro(atual_id=None):
    ctrl = ControllerLivro()
    print("\nLivros cadastrados:")
    Relatorios().tabela(*ctrl.listar())
    while True:
        id_livro = ler_inteiro("ID do livro", minimo=1, atual=atual_id)
        livro = ctrl.buscar(id_livro)
        if livro:
            return livro
        print("  Livro não encontrado.")


def form_pedido(atual: Pedido = None):
    p = Pedido(atual.get_id_pedido() if atual else None)
    p.set_livro(_escolher_livro(atual.get_livro().get_id_livro() if atual else None))
    p.set_cliente(ler_texto("Cliente", atual=atual.get_cliente() if atual else None, tamanho_max=100))
    p.set_quantidade(ler_inteiro("Quantidade", minimo=1, atual=atual.get_quantidade() if atual else None))
    p.set_data_pedido(ler_data("Data do pedido", atual=atual.get_data_pedido() if atual else None))
    return p
