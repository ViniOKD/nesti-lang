from nesti_symbols import TabelaSimbolos, Simbolo
from nesti_ast import *

class Walker:
    def __init__(self, tabela_simbolos: TabelaSimbolos):
        self.tabela_simbolos = tabela_simbolos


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


    def visita_programa(self, no):
        return self.visita(no.escopo)

    def visita_escopo(self, no):
        for declaracao_variavel in no.declaracoes_variaveis:
            self.visita(declaracao_variavel)

    def visita_declaracaovariavel(self, no):
        nome = no.nome.nome
        simbolo = Simbolo(
            nome=nome,
            categoria="var",
            tipo=no.tipo,
            linha=no.linha,
            nivel=self.tabela_simbolos.nivel
        )
        instalar = self.tabela_simbolos.instalar(simbolo)
        if not instalar:
            print(f"Erro semântico na linha {no.linha}: variável '{nome}' já declarada neste escopo")
            return 
        
        if no.inicializacao is not None:
            tipo_inicializacao = self.visita(no.inicializacao)
            if (tipo_inicializacao is not None) and (no.tipo != tipo_inicializacao):
                print(
                    f"Erro semântico na linha {no.linha}: "
                    f"tipo incompatível na inicialização da variável '{nome}'. "
                    f"Esperado '{no.tipo.value}', encontrado '{tipo_inicializacao.value}'."
                )
            
    def visita_operacaobinaria(self, no):
        tipo_esquerdo = self.visita(no.esquerda)
        tipo_direito = self.visita(no.direita)

        if tipo_esquerdo is None or tipo_direito is None:
            return None

        operador = no.operador

        if operador in ("+", "-", "*", "/"):
            if tipo_esquerdo is Tipo.INT and tipo_direito is Tipo.INT:
                return Tipo.INT

            esperado = "int"
            

        elif operador in ("<", "<=", ">", ">="):
            if tipo_esquerdo is Tipo.INT and tipo_direito is Tipo.INT:
                return Tipo.BOOL

            esperado = "int"
            


        elif operador in ("==", "!="):
            if tipo_esquerdo is tipo_direito and tipo_esquerdo in (Tipo.INT, Tipo.BOOL):
                return Tipo.BOOL

            esperado = "operandos do mesmo tipo (int ou bool)"
            

        elif operador in ("&&", "||"):
            if tipo_esquerdo is Tipo.BOOL and tipo_direito is Tipo.BOOL:
                return Tipo.BOOL

            esperado = "bool"
            

        else:
            print(
                f"Erro semântico na linha {no.linha}: "
                f"operador desconhecido '{operador}'."
            )
            return None

        print(
            f"Erro semântico na linha {no.linha}: "
            f"operandos incompatíveis para o operador '{operador}'. "
            f"Esperado: {esperado}. "
            f"Encontrado: '{tipo_esquerdo.value}' e '{tipo_direito.value}'."
        )
        return None

    def visita_operacaounaria(self, no):
        tipo_operando = self.visita(no.operando)
        operador = no.operador

        if tipo_operando is None:
            return None

        if operador == "-":
            if tipo_operando == Tipo.INT:
                return Tipo.INT
            else:
                print(
                    f"Erro semântico na linha {no.linha}: "
                    f"operando incompatível com operador '{operador}'"
                    )
                return None

        elif operador == "!":
            if tipo_operando == Tipo.BOOL:
                return Tipo.BOOL
            else:
                print(
                    f"Erro semântico na linha {no.linha}: "
                    f"operando incompatível com operador '{operador}'"
                )
                return None
        else:
            print(
                f"Erro semântico na linha {no.linha}"
                f"Operador desconhecido '{operador}'"
            )
            return None

    def visita_atribuicao(self, no):
        tipo_variavel = self.visita(no.variavel)
        tipo_valor = self.visita(no.valor)

        if tipo_variavel is None or tipo_valor is None:
            return None
        if tipo_variavel != tipo_valor:
            print(
                f"Erro semântico na linha {no.linha}: "
                f"atribuição incompatível para a variável '{no.variavel.nome.nome}'. "
                f"Esperado '{tipo_variavel.value}', encontrado '{tipo_valor.value}'."
            )
            return None

    def visita_if(self, no):
        tipo_condicao = self.visita(no.condicao)

        if tipo_condicao is not None and tipo_condicao is not Tipo.BOOL:
            print(
                f"Erro semântico na linha {no.linha}: "
                f"condição do 'if' deve ser do tipo 'bool', "
                f"mas foi encontrado '{tipo_condicao.value}'."
            )

        self.visita(no.then)
        self.visita(no.else_cmds)

    def visita_while(self, no):
        tipo_condicao = self.visita(no.condicao)
        if tipo_condicao is not None and tipo_condicao is not Tipo.BOOL:
            print(
                f"Erro semântico na linha {no.linha}: "
                f"condição do 'while' deve ser do tipo 'bool', "
                f"mas foi encontrado '{tipo_condicao.value}'."
            )
        self.visita(no.comandos)
        
    def visita_read(self, no):
        self.visita(no.variaveis)

    def visita_print(self, no):
        self.visita(no.expressoes)


    def visita_num(self, no):
        return Tipo.INT

    def visita_literalboolean(self, no):
        return Tipo.BOOL

    def visita_variavel(self, no):
        nome = no.nome.nome
        simbolo = self.tabela_simbolos.buscar(nome)
        if not simbolo:
            print(f"Erro semântico na linha {no.linha}: variavel {nome} não foi encontrada na tabela de símbolos")
            return

        if simbolo.categoria in ["var", "parametro"]:
            return simbolo.tipo

        print(
            f"Erro semântico na linha {no.linha}: "
            f"identificador '{nome}' não representa uma variável."
        )
        return None

    