import sys
import ply.yacc as yacc

from nesti_lexer import Lexer
import nesti_ast as ast


class Parser:
    tokens = Lexer.tokens
    start = 'program'


    def p_valor_num(self, p):
        """valor : NUM"""
        p[0] = ast.Num(p[1], linha=p.lineno(1))

    def p_valor_id(self, p):
        """valor : ID"""
        p[0] = ast.Id(p[1], linha=p.lineno(1))


    def p_expressao(self, p):
        """
        expressao : expressao '+' termo
                  | expressao '-' termo
                  | termo
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                p[2],
                p[1],
                p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]


    def p_termo(self, p):
        """
        termo : termo '*' fator
              | termo '/' fator
              | fator
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                p[2],
                p[1],
                p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

      
    def p_fator_num(self, p):
        """fator : NUM"""
        p[0] = ast.Num(valor=p[1], linha=p.lineno(1))


    def p_fator_id(self, p):
        """fator : ID"""
        p[0] = ast.Id(nome=p[1], linha=p.lineno(1))
    

    def p_fator_paren(self, p):
        """fator : '(' expressao ')'"""
        p[0] = p[2]
 
    
    # Regra para representar produções vazias
    def p_empty(self, p):
        """empty : """
        pass


    # Erros sintáticos
    def p_error(self, p):
        self.tem_erro = True

        if p:
            print(f"ERRO SINTÁTICO na linha {p.lineno}: token inesperado {p.value!r}")
        else:
            print("ERRO SINTÁTICO: fim inesperado do arquivo")


    # Função para iniciar a análise sintática
    def parse(self, data, lexer):
        self.tem_erro = False
        lexer.input(data)
        return self.parser.parse(lexer=lexer)