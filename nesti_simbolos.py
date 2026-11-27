from dataclasses import dataclass
from nesti_ast import Tipo

@dataclass
class Simbolo:
    nome: str
    categoria: str
    tipo: Tipo
    linha: int
    nivel: int
    parametros: list[Tipo] | None = None
    deslocamento: int | None = None
    rotulo: str | None = None
    rotulo_saida: str | None = None

class TabelaSimbolos:
    def __init__(self, pai=None, nivel=0):
        self.simbolos : dict[str, Simbolo] = {}
        self.pai = pai
        self.nivel = nivel

    def instalar(self, simbolo : Simbolo) -> bool:
        if self.buscar_local(simbolo.nome) is not None:
            return False

        self.simbolos[simbolo.nome] = simbolo
        return True 

    def buscar(self, nome: str) -> Simbolo | None:
        simbolo = self.buscar_local(nome)
        if simbolo is not None:
            return simbolo
        if self.pai is not None:
            return self.pai.buscar(nome)
        return None

    def buscar_local(self, nome: str) -> Simbolo | None:
        return self.simbolos.get(nome)
    
    def remover(self, simbolo : Simbolo):
        return self.simbolos.pop(simbolo.nome)