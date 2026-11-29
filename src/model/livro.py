from model.autor import Autor


class Livro:
    def __init__(self, id_livro=None, titulo=None, genero=None, preco=None,
                 estoque=0, autor: Autor = None):
        self._id_livro = id_livro
        self._titulo = titulo
        self._genero = genero
        self._preco = preco
        self._estoque = estoque
        self._autor = autor  # associação: instância de Autor

    def get_id_livro(self): return self._id_livro
    def set_id_livro(self, v): self._id_livro = v
    def get_titulo(self): return self._titulo
    def set_titulo(self, v): self._titulo = v
    def get_genero(self): return self._genero
    def set_genero(self, v): self._genero = v
    def get_preco(self): return self._preco
    def set_preco(self, v): self._preco = v
    def get_estoque(self): return self._estoque
    def set_estoque(self, v): self._estoque = v
    def get_autor(self): return self._autor
    def set_autor(self, v): self._autor = v

    def to_string(self):
        autor = self._autor.get_nome() if self._autor else "-"
        return (f"Livro [{self._id_livro}] {self._titulo} | Gênero: {self._genero} | "
                f"R$ {float(self._preco):.2f} | Estoque: {self._estoque} | Autor: {autor}")
