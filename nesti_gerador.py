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

    def insere(self, instrucao):
        self.instrucoes.append(instrucao)


    # padronizacao de insercoes
    def insere_armz(self, nivel, deslocamento):
        self.insere(f"ARMZ {nivel},{deslocamento}")

    def insere_crct(self, valor):
        self.insere(f"CRCT {valor}")

    def insere_crvl(self, nivel, deslocamento):
        self.insere(f"CRVL {nivel},{deslocamento}")
    
    def gera(self, ast):
        self.instrucoes.clear()
        self.rotulo = 0
        self.visita(ast)
        return self.instrucoes.copy()

    def novo_rotulo(self):
        rotulo = f"R{self.rotulo}"
        self.rotulo+=1
        return rotulo


    def visita_programa(self, no: Programa):  
        self.insere("INPP")
        self.visita(no.escopo)

        qtd_var = len(no.escopo.declaracoes_variaveis)
        if qtd_var > 0:
            self.insere(f"DMEM {qtd_var}")

        self.insere("PARA")
        self.insere("FIM")

    def visita_escopo(self, no: Escopo):
        for indice, declaracao in enumerate(no.declaracoes_variaveis):
            simbolo = self.tabela_simbolos.buscar_local(declaracao.nome.nome)
            simbolo.deslocamento = indice

        qtd_var = len(no.declaracoes_variaveis)
        if qtd_var > 0:
            self.insere(f"AMEM {qtd_var}")

        if len(no.declaracoes_funcoes) > 0:
            rotulo_principal = self.novo_rotulo()
            self.insere(f"DSVS {rotulo_principal}")

            for funcao in no.declaracoes_funcoes:
                self.visita(funcao)

            self.insere(f"{rotulo_principal}: NADA")


        self.visita(no.declaracoes_variaveis)
        self.visita(no.comandos)

    def visita_declaracaovariavel(self, no: DeclaracaoVariavel):
        if no.inicializacao is None:
            return

        simbolo = self.tabela_simbolos.buscar_local(no.nome.nome)
        self.visita(no.inicializacao)
        self.insere_armz(simbolo.nivel, simbolo.deslocamento)


    def visita_num(self, no: Num):
        self.insere_crct(no.valor)

    def visita_literalboolean(self, no: LiteralBoolean):
        self.insere_crct(int(no.valor))

    def visita_atribuicao(self, no: Atribuicao):
        nome = no.variavel.nome.nome
        simbolo = self.tabela_simbolos.buscar(nome)
        self.visita(no.valor)
        self.insere_armz(simbolo.nivel, simbolo.deslocamento)

    def visita_variavel(self, no : Variavel):
        simbolo = self.tabela_simbolos.buscar(no.nome.nome)
        self.insere_crvl(simbolo.nivel, simbolo.deslocamento)

    def visita_operacaobinaria(self, no: OperacaoBinaria):
        self.visita(no.esquerda)
        self.visita(no.direita)
        self.insere(instrucoes_binarias[no.operador])

    def visita_operacaounaria(self, no: OperacaoUnaria):
        self.visita(no.operando)
        self.insere(instrucoes_unarias[no.operador])

    def visita_print(self, no : Print):
        for expressao in no.expressoes:
            self.visita(expressao)
            self.insere("IMPR")

    def visita_read(self, no: Read):
        for var in no.variaveis:
            simbolo = self.tabela_simbolos.buscar(var.nome.nome)
            self.insere("LEIT")
            self.insere_armz(simbolo.nivel, simbolo.deslocamento)

    def visita_if(self, no: If):
        destino_fim = self.novo_rotulo()
        tem_else = no.else_cmds is not None
        destino_else = self.novo_rotulo() if tem_else else destino_fim

        self.visita(no.condicao) # gera codigo da condicao do if(condicao)
        self.insere(f"DSVF {destino_else}") # se a condicao for falsa vai pro else, ou pro fim do if
        self.visita(no.then) # gera o bloco 'then'

        if tem_else: # se tiver else ele vai criar um novo rotulo com os comandos do bloco else
            self.insere(f"DSVS {destino_fim}")
            self.insere(f"{destino_else}: NADA")
            self.visita(no.else_cmds)

        self.insere(f"{destino_fim}: NADA") # Rotula o final

    def visita_while(self, no: While):
        inicio = self.novo_rotulo()
        fim = self.novo_rotulo()

        self.insere(f"{inicio}: NADA") # marca inicio do laco
        self.visita(no.condicao) # gera a condicao, tipo while (x < 3)
        self.insere(f"DSVF {fim}") # se a condicao de cima for falsa, pula pro final, fim do loop

        self.visita(no.comandos) # instrucoes do corpo do laco
        self.insere(f"DSVS {inicio}") # volta pro inicio

        self.insere(f"{fim}: NADA") # marca o ponto que a execucao cotinua depois do laco

    def visita_declaracaofuncao(self, no: DeclaracaoFuncao):
        rotulo = self.novo_rotulo()

        simbulo_funcao = self.tabela_simbolos.buscar(no.nome.nome)
        simbulo_funcao.rotulo = rotulo

        self.insere(f"{rotulo}: NADA")
        self.insere(f"ENPR {self.tabela_simbolos.nivel +1}")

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
                nome = parametro.nome.nome
                tipo = parametro.tipo

                simbolo = Simbolo(
                    nome = parametro.nome.nome,
                    categoria="parametro",
                    tipo = parametro.tipo,
                    linha = parametro.linha,
                    nivel = self.tabela_simbolos.nivel
                )
                simbolo.deslocamento = -(5 + (qtd_parametros -1 - indice))
                self.tabela_simbolos.instalar(simbolo)
            self.visita(no.escopo)

            if no.tipo_retorno is Tipo.VOID:
                self.insere(f"RTPR {qtd_parametros}")

        finally:
            self.tabela_simbolos = tabela_anterior
            self.funcao_atual = funcao_anterior

    def visita_return(self, no: Return):
        qtd_parametros = len(self.funcao_atual.parametros)
        if no.valor is not None:
            self.visita(no.valor)
            deslocamento_retorno = -(5 + qtd_parametros)
            self.insere_armz(self.tabela_simbolos.nivel, deslocamento_retorno)
        self.insere(f"RTPR {qtd_parametros}")

    def visita_callexpr(self, no: CallExpr):
        self.insere("AMEM 1")
        for arg in no.args:
            self.visita(arg)

        simbolo = self.tabela_simbolos.buscar(no.nome.nome)
        self.insere(f"CHPR {simbolo.rotulo}, {self.tabela_simbolos.nivel}")

    def visita_callcmd(self, no: CallCmd):
        chamada = no.call
        simbolo = chamada.simbolo
 
        if simbolo.tipo is Tipo.VOID:
            for arg in chamada.args:
                self.visita(arg)
            self.insere(f"CHPR {simbolo.rotulo}, {self.tabela_simbolos.nivel}")
        else:
            self.visita(chamada)
            self.insere("DMEM 1")