"""Script principal: une menus, controllers e relatórios."""
from pymongo.errors import PyMongoError

from controller.controller_autor import ControllerAutor
from controller.controller_livro import ControllerLivro
from controller.controller_pedido import ControllerPedido
from reports.relatorios import Relatorios
from utils import config
from utils.entrada import (limpar_tela, pausar, cabecalho, exibir_menu, ler_opcao,
                           ler_inteiro, confirmar)
from utils.formularios import form_autor, form_livro, form_pedido
from utils.splash_screen import SplashScreen

# opção do menu -> (nome, controller, formulário)
ENTIDADES = {
    "1": ("Autores", ControllerAutor(), form_autor),
    "2": ("Livros", ControllerLivro(), form_livro),
    "3": ("Pedidos", ControllerPedido(), form_pedido),
}
relatorios = Relatorios()


def escolher_entidade(titulo):
    exibir_menu(titulo, config.MENU_ENTIDADES)
    op = ler_opcao(["0", "1", "2", "3"])
    return None if op == "0" else ENTIDADES[op]


def menu_relatorios():
    while True:
        exibir_menu("RELATÓRIOS", config.MENU_RELATORIOS)
        op = ler_opcao(["0", "1", "2", "3"])
        if op == "0":
            return
        limpar_tela()
        if op == "1":
            cabecalho("VENDAS POR GÊNERO")
            relatorios.vendas_por_genero()
        elif op == "2":
            cabecalho("VENDAS POR AUTOR")
            relatorios.vendas_por_autor()
        else:
            cabecalho("PEDIDOS DETALHADOS")
            relatorios.pedidos_detalhados()
        pausar()


def inserir():
    while True:
        entidade = escolher_entidade("INSERIR DOCUMENTOS")
        if entidade is None:
            return
        nome, ctrl, formulario = entidade
        limpar_tela()
        cabecalho(f"INSERIR - {nome.upper()}")
        obj = formulario()
        try:
            ctrl.inserir(obj)
            print("\n  Documento inserido com sucesso:")
            print("  " + ctrl.buscar(_id(obj)).to_string())
        except ValueError as e:
            print(f"\n  Documento NÃO inserido: {e}")
        if not confirmar("\nDeseja inserir mais algum documento?"):
            return


def remover():
    while True:
        entidade = escolher_entidade("REMOVER DOCUMENTOS")
        if entidade is None:
            return
        nome, ctrl, _ = entidade
        limpar_tela()
        cabecalho(f"REMOVER - {nome.upper()}")
        colunas, linhas = ctrl.listar()
        relatorios.tabela(colunas, linhas)
        if linhas:
            id_reg = ler_inteiro("\nID do documento a remover", minimo=1)
            if not ctrl.existe(id_reg):
                print("  Documento não encontrado.")
            else:
                print("\n  " + ctrl.buscar(id_reg).to_string())
                if not confirmar("\nConfirma a remoção deste documento?"):
                    return  # "Não" volta ao menu principal
                dependentes = ctrl.contar_dependentes(id_reg)
                if dependentes > 0:
                    print(f"\n  Este documento é referenciado por {dependentes} documento(s) em outra coleção.")
                    if confirmar("  Deseja remover também os documentos dependentes (coleção filha)?"):
                        ctrl.excluir(id_reg, em_cascata=True)
                        print("  Documento e dependentes removidos.")
                    else:
                        print("  Remoção cancelada: o documento não pode ser excluído enquanto houver dependentes.")
                else:
                    ctrl.excluir(id_reg)
                    print("  Documento removido com sucesso.")
        if not confirmar("\nDeseja remover mais algum documento?"):
            return


def atualizar():
    while True:
        entidade = escolher_entidade("ATUALIZAR DOCUMENTOS")
        if entidade is None:
            return
        nome, ctrl, formulario = entidade
        limpar_tela()
        cabecalho(f"ATUALIZAR - {nome.upper()}")
        colunas, linhas = ctrl.listar()
        relatorios.tabela(colunas, linhas)
        if linhas:
            id_reg = ler_inteiro("\nID do documento a atualizar", minimo=1)
            if not ctrl.existe(id_reg):
                print("  Documento não encontrado.")
            else:
                atual = ctrl.buscar(id_reg)
                print("\n  " + atual.to_string())
                print("\n  (pressione ENTER para manter o valor entre colchetes)\n")
                novo = formulario(atual)
                try:
                    ctrl.atualizar(novo)
                    print("\n  Documento atualizado:")
                    print("  " + ctrl.buscar(id_reg).to_string())
                except ValueError as e:
                    print(f"\n  Documento NÃO atualizado: {e}")
        if not confirmar("\nDeseja atualizar mais algum documento?"):
            return


def _id(obj):
    for metodo in ("get_id_autor", "get_id_livro", "get_id_pedido"):
        if hasattr(obj, metodo):
            return getattr(obj, metodo)()


def main():
    limpar_tela()
    SplashScreen().exibir()
    pausar()
    while True:
        exibir_menu("MENU PRINCIPAL - SISTEMA DE LIVRARIA", config.MENU_PRINCIPAL)
        op = ler_opcao(["0", "1", "2", "3", "4"])
        try:
            if op == "1":
                menu_relatorios()
            elif op == "2":
                inserir()
            elif op == "3":
                remover()
            elif op == "4":
                atualizar()
            else:
                limpar_tela()
                print("Obrigado por utilizar o Sistema de Livraria. Até logo!")
                return
        except PyMongoError as e:
            print(f"\n  Erro no MongoDB: {e}")
            pausar()


if __name__ == "__main__":
    main()
