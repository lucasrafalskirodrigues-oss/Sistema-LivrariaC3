from model.livro import Livro


class Pedido:
    def __init__(self, id_pedido=None, livro: Livro = None, cliente=None,
                 quantidade=None, data_pedido=None):
        self._id_pedido = id_pedido
        self._livro = livro  # associação: instância de Livro
        self._cliente = cliente
        self._quantidade = quantidade
        self._data_pedido = data_pedido  # 'DD/MM/AAAA' ou None (= hoje)

    def get_id_pedido(self): return self._id_pedido
    def set_id_pedido(self, v): self._id_pedido = v
    def get_livro(self): return self._livro
    def set_livro(self, v): self._livro = v
    def get_cliente(self): return self._cliente
    def set_cliente(self, v): self._cliente = v
    def get_quantidade(self): return self._quantidade
    def set_quantidade(self, v): self._quantidade = v
    def get_data_pedido(self): return self._data_pedido
    def set_data_pedido(self, v): self._data_pedido = v

    def to_string(self):
        livro = self._livro.get_titulo() if self._livro else "-"
        return (f"Pedido [{self._id_pedido}] Cliente: {self._cliente} | Livro: {livro} | "
                f"Qtd: {self._quantidade} | Data: {self._data_pedido or '-'}")
