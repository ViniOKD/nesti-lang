import sys
import ply.yacc as yacc

from nesti_lexer import Lexer
import nesti_ast as ast


class Parser:
    tokens = Lexer.tokens
    start = 'program'

    def __init__(self):
        self.tem_erro = False
        self.parser = yacc.yacc(module=self)


    def p_programa(self, p):
        """
        program : PROGRAM ID ABRECHAVE declaracoes_variaveis declaracoes_funcoes comandos FECHACHAVE
        """
        nome = ast.Id(
            nome=p[2],
            linha=p.lineno(2)
        )
        escopo = ast.Escopo(
            declaracoes_variaveis=p[4],
            declaracoes_funcoes=p[5],
            comandos=p[6],
            linha=p.lineno(3)
        )

        p[0] = ast.Programa(
            nome=nome,
            escopo=escopo,
            linha=p.lineno(1)
        )

    def p_declaracoes_variaveis(self, p):
        """
        declaracoes_variaveis : declaracoes_variaveis declaracao_variavel
                              | empty
        """
        if len(p) == 3:
            p[1].append(p[2])
            p[0] = p[1]
        else:
            p[0] =[]

    def p_declaracao_variavel(self, p):
        """
        declaracao_variavel : tipo ID PONTOVIRG
                            | tipo ID ATRIB expressao PONTOVIRG
        """
        nome = ast.Id(
            nome=p[2],
            linha=p.lineno(2)
        )

        if len(p) == 4:
            inicializacao = None
        else:
            inicializacao = p[4]

        p[0] = ast.DeclaracaoVariavel(
            nome=nome,
            tipo=p[1],
            inicializacao=inicializacao,
            linha=p.lineno(2)
        )

    def p_declaracoes_funcoes(self , p):
        """
        declaracoes_funcoes : declaracoes_funcoes declaracao_funcao
                            | empty
        """
        if len(p) == 3:
            p[1].append(p[2])
            p[0] = p[1]
        else:
            p[0] =[]

    def p_declaracao_funcao(self, p):
        """
        declaracao_funcao : FUN ID ABREPAR parametros_opcionais FECHAPAR SETATIPO tipo_retorno ABRECHAVE declaracoes_variaveis declaracoes_funcoes comandos FECHACHAVE
        """
        nome = ast.Id(
            nome=p[2],
            linha=p.lineno(2)
        )
        escopo=ast.Escopo(
            declaracoes_variaveis=p[9],
            declaracoes_funcoes=p[10],
            comandos=p[11],
            linha=p.lineno(8)
        )
        p[0] = ast.DeclaracaoFuncao(
            nome=nome,
            parametros=p[4],
            tipo_retorno=p[7],
            escopo=escopo,
            linha=p.lineno(1)
        )



    def p_parametros_opcionais(self, p):
        """
        parametros_opcionais : lista_parametros
                            | empty
        """
        p[0] = p[1]


    def p_lista_parametros(self, p):
        """
        lista_parametros : lista_parametros VIRG parametro
                        | parametro
        """
        if len(p) == 4:
            p[1].append(p[3])
            p[0] = p[1]
        else:
            p[0] = [p[1]]

    def p_parametro(self, p):
        """
        parametro : tipo ID
        """
        nome = ast.Id(
            nome=p[2],
            linha=p.lineno(2)
        )

        p[0] = ast.Parametro(
            nome=nome,
            tipo=p[1],
            linha=p.lineno(2)
        )



    def p_comandos(self, p):
        """
        comandos : comandos comando
                 | empty
        """
        if len(p) == 3:
            p[1].append(p[2])
            p[0] = p[1]
        else:
            p[0] =[]

    def p_comando(self, p):
        """
        comando : atribuicao
                | condicional
                | repeticao
                | retorno
                | leitura
                | escrita
                | chamada_comando
        """
        p[0] = p[1]

    def p_tipo(self, p):
        """
        tipo : INT
             | BOOL
        """
        if p.slice[1].type == "INT":
            p[0] = ast.Tipo.INT
        else:
            p[0] = ast.Tipo.BOOL

    def p_tipo_retorno(self, p):
        """
        tipo_retorno : INT
                     | BOOL
                     | VOID 
        """
        if p.slice[1].type == "INT":
            p[0] = ast.Tipo.INT
        elif p.slice[1].type == "BOOL":
            p[0] = ast.Tipo.BOOL
        else:
            p[0] = ast.Tipo.VOID




    def p_expressao(self, p):
        """
        expressao : expressao_ou
        """
        p[0] = p[1]  

    def p_expressao_ou(self, p):
        """
        expressao_ou : expressao_ou OR expressao_e
                      | expressao_e
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_e(self, p):
        """
        expressao_e : expressao_e AND expressao_igualdade
                     | expressao_igualdade
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_igualdade(self, p):
        """
        expressao_igualdade : expressao_igualdade IGUAL expressao_relacional
                            | expressao_igualdade DIFERENTE expressao_relacional
                            | expressao_relacional
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_relacional(self, p):
        """
        expressao_relacional : expressao_aditiva MENOR expressao_aditiva
                            | expressao_aditiva MENORIGUAL expressao_aditiva
                            | expressao_aditiva MAIOR expressao_aditiva
                            | expressao_aditiva MAIORIGUAL expressao_aditiva
                            | expressao_aditiva
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_aditiva(self, p):
        """
        expressao_aditiva : expressao_aditiva MAIS expressao_multiplicativa
                        | expressao_aditiva MENOS expressao_multiplicativa
                        | expressao_multiplicativa
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_multiplicativa(self, p):
        """
        expressao_multiplicativa : expressao_multiplicativa MULTIPLICACAO expressao_unaria
                                | expressao_multiplicativa DIVISAO expressao_unaria
                                | expressao_unaria
        """
        if len(p) == 4:
            p[0] = ast.OperacaoBinaria(
                operador=p[2],
                esquerda=p[1],
                direita=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_unaria(self, p):
        """
        expressao_unaria : MENOS expressao_unaria
                        | NEGACAO expressao_unaria
                        | expressao_primaria
        """
        if len(p) == 3:
            p[0] = ast.OperacaoUnaria(
                operador=p[1],
                operando=p[2],
                linha=p.lineno(1)
            )
        else:
            p[0] = p[1]

    def p_expressao_primaria(self, p):
        """
        expressao_primaria : NUM
                        | TRUE
                        | FALSE
                        | ID
                        | chamada
                        | ABREPAR expressao FECHAPAR
        """
        if len(p) == 2:
            if p.slice[1].type == "NUM":
                p[0] = ast.Num(
                    valor=p[1],
                    linha=p.lineno(1)
                )
            elif p.slice[1].type == "TRUE":
                p[0] = ast.LiteralBoolean(
                    valor=True,
                    linha=p.lineno(1)
                )
            elif p.slice[1].type == "FALSE":
                p[0] = ast.LiteralBoolean(
                    valor=False,
                    linha=p.lineno(1)
                )
            elif p.slice[1].type == "ID":
                identificador = ast.Id(
                    nome=p[1],
                    linha=p.lineno(1)
                )

                p[0] = ast.Variavel(
                    nome=identificador,
                    linha=p.lineno(1)
                )
            else:
                p[0] = p[1]
        else:
            p[0] = p[2]

    def p_chamada(self, p):
        """
        chamada : ID ABREPAR argumentos_opcionais FECHAPAR
        """
        nome = ast.Id(
            nome=p[1],
            linha=p.lineno(1)
        )

        p[0] = ast.CallExpr(
            nome=nome,
            args=p[3],
            linha=p.lineno(1)
        )

    def p_argumentos_opcionais(self, p):
        """
        argumentos_opcionais : lista_expressoes
                            | empty
        """
        p[0] = p[1]

    def p_lista_expressoes(self, p):
        """
        lista_expressoes : lista_expressoes VIRG expressao
                        | expressao
        """
        if len(p) == 4:
            p[1].append(p[3])
            p[0] = p[1]
        else:
            p[0] = [p[1]]

    def p_chamada_comando(self, p):
        """
        chamada_comando : chamada PONTOVIRG
        """
        p[0] = ast.CallCmd(
            call=p[1],
            linha=p[1].linha
        )

    def p_atribuicao(self, p):
        """
        atribuicao : ID ATRIB expressao PONTOVIRG
        """
        identificador = ast.Id(
                    nome=p[1],
                    linha=p.lineno(1)
                )
        variavel = ast.Variavel(
            nome=identificador,
            linha=identificador.linha
        )


        p[0] = ast.Atribuicao(
            variavel=variavel,
            valor=p[3],
            linha=p.lineno(1)
        )

    def p_condicional(self, p):
        """
        condicional : IF ABREPAR expressao FECHAPAR bloco
                    | IF ABREPAR expressao FECHAPAR bloco ELSE bloco
        """
        if len(p) == 6:
            condicao = p[3]
            then_cmds = p[5]
            else_cmds = None
        else:
            condicao = p[3]
            then_cmds = p[5]
            else_cmds = p[7]

        p[0] = ast.If(
            condicao=condicao,
            then=then_cmds,
            else_cmds=else_cmds,
            linha=p.lineno(1)
        )


    def p_bloco(self, p): 
        """
        bloco : ABRECHAVE comandos FECHACHAVE
        """
        p[0] = p[2]

    def p_repeticao(self, p):
        """
        repeticao : WHILE ABREPAR expressao FECHAPAR bloco
        """

        p[0] = ast.While(
            condicao=p[3],
            comandos=p[5],
            linha=p.lineno(1)
        )

    def p_retorno(self, p):
        """
        retorno : RETURN PONTOVIRG
                | RETURN expressao PONTOVIRG
        """
        if len(p) == 4:
            expressao = p[2]
        else:
            expressao = None
        p[0] = ast.Return(
            valor=expressao,
            linha=p.lineno(1)
        )

    def p_leitura(self, p):
        """
        leitura : READ ABREPAR lista_identificadores FECHAPAR PONTOVIRG
        """
        p[0] = ast.Read(
            variaveis=p[3],
            linha=p.lineno(1)
        )

    # Regra para representar produções vazias
    def p_empty(self, p):
        """empty : """
        p[0] = []

    def p_lista_identificadores(self, p):
        """
        lista_identificadores : lista_identificadores VIRG ID
                            | ID
        """
        if len(p) == 4:
            identificador = ast.Id(
                nome=p[3],
                linha=p.lineno(3)
            )
            var = ast.Variavel(
                nome=identificador,
                linha=identificador.linha)

            p[1].append(var)
            p[0] = p[1]
        else:
            identificador = ast.Id(
                nome=p[1],
                linha=p.lineno(1)
            )
            var = ast.Variavel(
                nome=identificador,
                linha=identificador.linha)
            p[0] = [var]

    def p_escrita(self, p):
        """
        escrita : PRINT ABREPAR lista_expressoes FECHAPAR PONTOVIRG
        """
        p[0] = ast.Print(
            expressoes=p[3],
            linha=p.lineno(1)
        )

    

    # Erros sintáticos
    def p_error(self, p):
        self.tem_erro = True
        if self.lexer.tem_erro:
            return

        if p:
            print(f"ERRO SINTÁTICO na linha {p.lineno}: token inesperado {p.value!r}")
        else:
            print("ERRO SINTÁTICO: fim inesperado do arquivo")


    # Função para iniciar a análise sintática
    def parse(self, data, lexer):
        self.tem_erro = False
        self.lexer = lexer
        lexer.input(data)
        return self.parser.parse(lexer=lexer)