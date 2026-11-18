from nesti_simbolos import TabelaSimbolos

class Visitador:
    def __init__(self, tabela_simbolos: TabelaSimbolos):
        self.tabela_simbolos = tabela_simbolos
        self.funcao_atual = None
        self.erros = []
        self.encontrou_return = False

    def visita(self, no):
        if no is None:
            return

        if isinstance(no, list):
            for x in no:
                self.visita(x)
            return

        nome_metodo = f'visita_{type(no).__name__.lower()}'
        visitor = getattr(self, nome_metodo, self.visita_padrao)
        return visitor(no)

    def visita_padrao(self, no):
        raise NotImplementedError(f'visita nao implementada: {type(no).__name__}')  