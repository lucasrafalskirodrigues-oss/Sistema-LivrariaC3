class Autor:
    def __init__(self, id_autor=None, nome=None, nacionalidade=None):
        self._id_autor = id_autor
        self._nome = nome
        self._nacionalidade = nacionalidade

    def get_id_autor(self): return self._id_autor
    def set_id_autor(self, v): self._id_autor = v
    def get_nome(self): return self._nome
    def set_nome(self, v): self._nome = v
    def get_nacionalidade(self): return self._nacionalidade
    def set_nacionalidade(self, v): self._nacionalidade = v

    def to_string(self):
        return (f"Autor [{self._id_autor}] {self._nome} "
                f"- Nacionalidade: {self._nacionalidade or '-'}")
