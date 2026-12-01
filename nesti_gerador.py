from visitador import Visitador
from nesti_simbolos import Simbolo, TabelaSimbolos
from nesti_ast import *

instrucoes_binarias = {
    "+": "SOMA",
    "-": "SUBT",
    "*": "MULT",
    "/": "DIVI",
    "<": "CMME",
    "<=": "CMEG",
    ">": "CMMA",
    ">=": "CMAG",
    "==": "CMIG",
    "!=": "CMDG",
    "&&": "CONJ",
    "||": "DISJ"
}

instrucoes_unarias = {
    "-": "INVR",
    "!": "NEGA",
}


class GeradorCodigoMEPA(Visitador):
    def __init__(self, tabela: TabelaSimbolos):
        super().__init__(tabela)
        self.instrucoes: list[str] = []
        self.rotulo = 0

    def gera(self, instrucao):
        self.instrucoes.append(instrucao)


    # padronizacao de insercoes
    def gera_armz(self, nivel, deslocamento):
        self.gera(f"ARMZ {nivel},{deslocamento}")

    def gera_crct(self, valor):
        self.gera(f"CRCT {valor}")

    def gera_crvl(self, nivel, deslocamento):
        self.gera(f"CRVL {nivel},{deslocamento}")
    
    def inicializa(self, ast):
        self.instrucoes.clear()
        self.rotulo = 0
        self.visita(ast)
        return self.instrucoes.copy()

    def novo_rotulo(self):
        rotulo = f"R{self.rotulo}"
        self.rotulo+=1
        return rotulo


    def visita_programa(self, no: Programa):  
        self.gera("INPP")
        self.visita(no.escopo)

        qtd_var = len(no.escopo.declaracoes_variaveis)
        if qtd_var > 0:
            self.gera(f"DMEM {qtd_var}")

        self.gera("PARA")
        self.gera("FIM")

    def visita_escopo(self, no: Escopo):
        for indice, declaracao in enumerate(no.declaracoes_variaveis):
            simbolo = declaracao.simbolo
            simbolo.deslocamento = indice

        qtd_var = len(no.declaracoes_variaveis)
        if qtd_var > 0:
            self.gera(f"AMEM {qtd_var}")

        if len(no.declaracoes_funcoes) > 0:
            rotulo_principal = self.novo_rotulo()
            self.gera(f"DSVS {rotulo_principal}")

            for funcao in no.declaracoes_funcoes:
                funcao.simbolo.rotulo = self.novo_rotulo()

            for funcao in no.declaracoes_funcoes:
                self.visita(funcao)

            self.gera(f"{rotulo_principal}: NADA")


        self.visita(no.declaracoes_variaveis)
        self.visita(no.comandos)

    def visita_declaracaovariavel(self, no: DeclaracaoVariavel):
        if no.inicializacao is None:
            return

        simbolo = no.simbolo
        self.visita(no.inicializacao)
        self.gera_armz(simbolo.nivel, simbolo.deslocamento)


    def visita_num(self, no: Num):
        self.gera_crct(no.valor)

    def visita_literalboolean(self, no: LiteralBoolean):
        self.gera_crct(int(no.valor))

    def visita_atribuicao(self, no: Atribuicao):
        simbolo = no.variavel.simbolo
        self.visita(no.valor)
        self.gera_armz(simbolo.nivel, simbolo.deslocamento)

    def visita_variavel(self, no : Variavel):
        simbolo = no.simbolo
        self.gera_crvl(simbolo.nivel, simbolo.deslocamento)

    def visita_operacaobinaria(self, no: OperacaoBinaria):
        self.visita(no.esquerda)
        self.visita(no.direita)
        self.gera(instrucoes_binarias[no.operador])

    def visita_operacaounaria(self, no: OperacaoUnaria):
        self.visita(no.operando)
        self.gera(instrucoes_unarias[no.operador])

    def visita_print(self, no : Print):
        for expressao in no.expressoes:
            self.visita(expressao)
            self.gera("IMPR")

    def visita_read(self, no: Read):
        for var in no.variaveis:
            simbolo = var.simbolo
            self.gera("LEIT")
            self.gera_armz(simbolo.nivel, simbolo.deslocamento)

    def visita_if(self, no: If):
        destino_fim = self.novo_rotulo()
        tem_else = no.else_cmds is not None
        destino_else = self.novo_rotulo() if tem_else else destino_fim

        self.visita(no.condicao) # gera codigo da condicao do if(condicao)
        self.gera(f"DSVF {destino_else}") # se a condicao for falsa vai pro else, ou pro fim do if
        self.visita(no.then) # gera o bloco 'then'

        if tem_else: # se tiver else ele vai criar um novo rotulo com os comandos do bloco else
            self.gera(f"DSVS {destino_fim}")
            self.gera(f"{destino_else}: NADA")
            self.visita(no.else_cmds)

        self.gera(f"{destino_fim}: NADA") # Rotula o final

    def visita_while(self, no: While):
        inicio = self.novo_rotulo()
        fim = self.novo_rotulo()

        self.gera(f"{inicio}: NADA") # marca inicio do laco
        self.visita(no.condicao) # gera a condicao, tipo while (x < 3)
        self.gera(f"DSVF {fim}") # se a condicao de cima for falsa, pula pro final, fim do loop

        self.visita(no.comandos) # instrucoes do corpo do laco
        self.gera(f"DSVS {inicio}") # volta pro inicio

        self.gera(f"{fim}: NADA") # marca o ponto que a execucao cotinua depois do laco

    def visita_declaracaofuncao(self, no: DeclaracaoFuncao):
        rotulo = no.simbolo.rotulo

        simbulo_funcao = no.simbolo
        simbulo_funcao.rotulo = rotulo

        self.gera(f"{rotulo}: NADA")
        self.gera(f"ENPR {self.tabela_simbolos.nivel +1}")

        tabela_anterior = self.tabela_simbolos # salvando a tabela anterior
        funcao_anterior = getattr(self, "funcao_atual", None)

        self.funcao_atual = no
        self.tabela_simbolos = TabelaSimbolos(
            pai = tabela_anterior,
            nivel = tabela_anterior.nivel + 1
        )

        try:
            qtd_parametros = len(no.parametros)
            for indice, parametro in enumerate(no.parametros):
                parametro.simbolo.deslocamento = -(5 + (qtd_parametros - 1 - indice))
            
            self.visita(no.escopo)

            qtd_locais = len(no.escopo.declaracoes_variaveis)

            # No caso de uma funcao nao void nao ter retorno implicito, armazena o 0
            # tipo se tem uma funcao 
            # f(n) -> int {
            #     if (n > 0) {return 1}
            # }
            # essa funcao estava passando mas a mepa ia tentar pegar um valor "sujo" ou inexistente.
            if no.tipo_retorno is not Tipo.VOID:
                self.gera("CRCT 0")
                self.gera_armz(
                    self.tabela_simbolos.nivel,
                    -(5 + qtd_parametros)
                )

            # Desaloca variáveis locais
            if qtd_locais > 0:
                self.gera(f"DMEM {qtd_locais}")

            # Retorna ao chamador
            self.gera(f"RTPR {qtd_parametros}")

        finally:
            self.tabela_simbolos = tabela_anterior
            self.funcao_atual = funcao_anterior

    def visita_return(self, no: Return):
        qtd_parametros = len(self.funcao_atual.parametros)
        if no.valor is not None:
            self.visita(no.valor)
            deslocamento_retorno = -(5 + qtd_parametros)
            self.gera_armz(self.tabela_simbolos.nivel, deslocamento_retorno)
        qtd_locais = len(self.funcao_atual.escopo.declaracoes_variaveis)
        if qtd_locais > 0:
            self.gera(f"DMEM {qtd_locais}")
        self.gera(f"RTPR {qtd_parametros}")

    def visita_callexpr(self, no: CallExpr):
        self.gera("AMEM 1")
        for arg in no.args:
            self.visita(arg)

        simbolo = no.simbolo
        self.gera(f"CHPR {simbolo.rotulo},{self.tabela_simbolos.nivel}")

    def visita_callcmd(self, no: CallCmd):
        chamada = no.call
        simbolo = chamada.simbolo
 
        if simbolo.tipo is Tipo.VOID:
            for arg in chamada.args:
                self.visita(arg)
            self.gera(f"CHPR {simbolo.rotulo},{self.tabela_simbolos.nivel}")
        else:
            self.visita(chamada)
            self.gera("DMEM 1")