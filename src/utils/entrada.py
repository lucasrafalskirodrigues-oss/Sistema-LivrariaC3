"""Funções auxiliares de interface e leitura de dados no console."""
import os
from datetime import datetime

LARGURA = 60


def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    input("\nPressione ENTER para continuar...")


def cabecalho(titulo):
    print("=" * LARGURA)
    print(titulo.center(LARGURA))
    print("=" * LARGURA)


def exibir_menu(titulo, opcoes):
    limpar_tela()
    cabecalho(titulo)
    print(opcoes)
    print("-" * LARGURA)


def ler_opcao(validas, rotulo="Escolha uma opção"):
    while True:
        op = input(f"{rotulo}: ").strip()
        if op in validas:
            return op
        print("  Opção inválida. Tente novamente.")


def confirmar(pergunta):
    while True:
        r = input(f"{pergunta} (S/N): ").strip().upper()
        if r in ("S", "SIM"):
            return True
        if r in ("N", "NAO", "NÃO"):
            return False
        print("  Responda com S ou N.")


def ler_texto(rotulo, obrigatorio=True, atual=None, tamanho_max=None):
    """Se 'atual' for informado, ENTER mantém o valor atual."""
    while True:
        dica = f" [{atual}]" if atual not in (None, "") else ""
        valor = input(f"{rotulo}{dica}: ").strip()
        if not valor and atual not in (None, ""):
            return atual
        if not valor:
            if obrigatorio:
                print("  Campo obrigatório.")
                continue
            return None
        if tamanho_max and len(valor) > tamanho_max:
            print(f"  Máximo de {tamanho_max} caracteres.")
            continue
        return valor


def ler_inteiro(rotulo, minimo=None, atual=None):
    while True:
        dica = f" [{atual}]" if atual is not None else ""
        valor = input(f"{rotulo}{dica}: ").strip()
        if not valor and atual is not None:
            return int(atual)
        try:
            n = int(valor)
        except ValueError:
            print("  Informe um número inteiro.")
            continue
        if minimo is not None and n < minimo:
            print(f"  O valor mínimo é {minimo}.")
            continue
        return n


def ler_decimal(rotulo, minimo_exclusivo=0, atual=None):
    while True:
        dica = f" [{float(atual):.2f}]" if atual is not None else ""
        valor = input(f"{rotulo}{dica}: ").strip().replace(",", ".")
        if not valor and atual is not None:
            return float(atual)
        try:
            n = float(valor)
        except ValueError:
            print("  Informe um número (ex.: 39.90).")
            continue
        if n <= minimo_exclusivo:
            print(f"  O valor deve ser maior que {minimo_exclusivo}.")
            continue
        return round(n, 2)


def ler_data(rotulo, atual=None):
    """Formato DD/MM/AAAA. ENTER = valor atual (ou hoje, se não houver)."""
    while True:
        dica = f" [{atual}]" if atual else " [ENTER = hoje]"
        valor = input(f"{rotulo}{dica}: ").strip()
        if not valor:
            return atual  # None => o controller usa a data de hoje
        try:
            datetime.strptime(valor, "%d/%m/%Y")
            return valor
        except ValueError:
            print("  Data inválida. Use DD/MM/AAAA.")
