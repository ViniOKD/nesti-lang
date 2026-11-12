from nesti_symbols import TabelaSimbolos, Simbolo
from nesti_ast import *

class Walker:
    def __init__(self, tabela_simbolos: TabelaSimbolos):
        self.tabela_simbolos = tabela_simbolos
        self.funcao_atual = None
        self.erros = []
        self.encontrou_return= False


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
        self.visita(no.declaracoes_variaveis)

        funcoes = []

        for funcao in no.declaracoes_funcoes:
            if self.registrar_funcao(funcao):
                funcoes.append(funcao)

        for funcao in funcoes:
            self.visita(funcao)

    
        self.visita(no.comandos)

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
            self.erros.append(f"Erro semântico na linha {no.linha}: variável '{nome}' já declarada neste escopo")
            return 
        
        if no.inicializacao is not None:
            tipo_inicializacao = self.visita(no.inicializacao)
            if (tipo_inicializacao is not None) and (no.tipo != tipo_inicializacao):
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"tipo incompatível na inicialização da variável '{nome}'. "
                    f"Esperado '{no.tipo.value}', encontrado '{tipo_inicializacao.value}'."
                )

    def visita_declaracaofuncao(self, no):
        nome = no.nome.nome
        

    
        tab_filha = TabelaSimbolos(
            pai=self.tabela_simbolos,
            nivel=self.tabela_simbolos.nivel + 1
        )

        funcao_anterior = self.funcao_atual
        tabela_anterior = self.tabela_simbolos

        self.funcao_atual = no
        self.tabela_simbolos = tab_filha
        return_anterior = self.encontrou_return
        self.encontrou_return = False
        try:
            self.visita(no.parametros)
            self.visita(no.escopo)
            if no.tipo_retorno is not Tipo.VOID and not self.encontrou_return:
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"função '{nome}' não possui um retorno válido."
                )
        finally:
            self.encontrou_return = return_anterior
            self.tabela_simbolos = tabela_anterior
            self.funcao_atual = funcao_anterior

    def registrar_funcao(self, no):
        nome = no.nome.nome

        simbolo = Simbolo(
            nome=nome,
            categoria="fun",
            tipo=no.tipo_retorno,
            linha=no.linha,
            nivel=self.tabela_simbolos.nivel,
            parametros=[p.tipo for p in no.parametros]
        )

        if not self.tabela_simbolos.instalar(simbolo):
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"função '{nome}' já declarada neste escopo."
            )
            return False

        return True


    def visita_parametro(self, no):
        nome = no.nome.nome
        tipo = no.tipo
        simbolo = Simbolo(
            nome=nome,
            categoria="parametro",
            tipo=tipo,
            linha=no.linha,
            nivel=self.tabela_simbolos.nivel
        )

        instalar = self.tabela_simbolos.instalar(simbolo)
        if not instalar:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"parametro '{nome}' já declarado neste escopo.")
            return

    def verificar_chamada(self, no):
        nome = no.nome.nome
        simbolo = self.tabela_simbolos.buscar(nome)

        if simbolo is None:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"função '{nome}' não foi declarada ou não está visível neste escopo."
            )
            return None
        elif simbolo.categoria != "fun":
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"identificador '{nome}' não representa uma função."
            )
            return None


        tipos_args = [self.visita(arg) for arg in no.args]
        if any(tipo is None for tipo in tipos_args):
            return None

        if len(tipos_args) != len(simbolo.parametros):
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"função '{nome}' espera {len(simbolo.parametros)} argumento(s), "
                f"mas recebeu {len(tipos_args)}."
            )
            return None

        for posicao, (esperado, recebido) in enumerate(zip(simbolo.parametros, tipos_args), start=1):
            if esperado != recebido:
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"argumento {posicao} da função '{nome}' possui tipo incompatível. "
                    f"Esperado '{esperado.value}', recebido '{recebido.value}'."
                )
                return None

        return simbolo.tipo


    def visita_callexpr(self, no):
        tipo = self.verificar_chamada(no)

        if tipo is Tipo.VOID:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"função '{no.nome.nome}' do tipo 'void' não pode ser utilizada como expressão."
            )
            return None
        return tipo

    def visita_callcmd(self, no):
        self.verificar_chamada(no.call)

        

    def visita_return(self, no):
        if self.funcao_atual is None:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"comando 'return' fora de uma função."
            )
            return None

        tipo_esperado = self.funcao_atual.tipo_retorno

        if tipo_esperado is Tipo.VOID:
            if no.valor is not None:
                self.visita(no.valor)
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"função '{self.funcao_atual.nome.nome}' do tipo 'void' "
                    f"não pode retornar um valor."
                )
            return None

        if no.valor is None:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"função '{self.funcao_atual.nome.nome}' deve retornar "
                f"um valor do tipo '{tipo_esperado.value}'."
            )
            return None

        tipo_retornado = self.visita(no.valor)

        if tipo_retornado is None:
            return None

        if tipo_retornado is not tipo_esperado:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"retorno incompatível na função '{self.funcao_atual.nome.nome}'. "
                f"Esperado '{tipo_esperado.value}', "
                f"encontrado '{tipo_retornado.value}'."
            )
            return None

        self.encontrou_return = True

    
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
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"operador desconhecido '{operador}'."
            )
            return None

        self.erros.append(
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
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"operando incompatível com operador '{operador}'"
                    )
                return None

        elif operador == "!":
            if tipo_operando == Tipo.BOOL:
                return Tipo.BOOL
            else:
                self.erros.append(
                    f"Erro semântico na linha {no.linha}: "
                    f"operando incompatível com operador '{operador}'"
                )
                return None
        else:
            self.erros.append(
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
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"atribuição incompatível para a variável '{no.variavel.nome.nome}'. "
                f"Esperado '{tipo_variavel.value}', encontrado '{tipo_valor.value}'."
            )
            return None

    def visita_if(self, no):
        tipo_condicao = self.visita(no.condicao)

        if tipo_condicao is not None and tipo_condicao is not Tipo.BOOL:
            self.erros.append(
                f"Erro semântico na linha {no.linha}: "
                f"condição do 'if' deve ser do tipo 'bool', "
                f"mas foi encontrado '{tipo_condicao.value}'."
            )

        self.visita(no.then)
        self.visita(no.else_cmds)

    def visita_while(self, no):
        tipo_condicao = self.visita(no.condicao)
        if tipo_condicao is not None and tipo_condicao is not Tipo.BOOL:
            self.erros.append(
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
            self.erros.append(f"Erro semântico na linha {no.linha}: variavel {nome} não foi encontrada na tabela de símbolos")
            return

        if simbolo.categoria in ["var", "parametro"]:
            return simbolo.tipo

        self.erros.append(
            f"Erro semântico na linha {no.linha}: "
            f"identificador '{nome}' não representa uma variável."
        )
        return None

    