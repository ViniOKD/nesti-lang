import ply.lex as lex
import ply.yacc as yacc


reservadas = ('program', 'int', 'if', 'return', 'true', 'fun'
                'bool', 'else', 'read', 'false', 'void', 'while', 'print')


simbolos = ('ABREPAR', 'FECHARPAR', 'ABRECHAVE', 'FECHACHAVE', 'SETATIPO', 'DIFERENTE', 'MAIOR',
            'MENOS', 'AND', 'ATRIB', 'MENOR', 'MAIORIGUAL', 'MULTIPLICACAO', 'OR', 'PONTOVIRG',
            'IGUAL', 'MENORIGUAL', 'MAIS', 'DIVISAO', 'EXCLAMACAO')

tokens = simbolos + reservadas

t_ABREPAR = r'\('
t_FECHAPAR = r'\)'
t_ABRECHAVE = r'\{'
t_FECHACHAVE = r'\}'
t_SETATIPO = r'->'
t_DIFERENTE = r'!='
t_MAIOR = r'>'
t_MENOS = r'-'
t_AND = r'&&'
t_ATRIB = r'='
t_MENOR = r'<'
t_MAIORIGUAL = r'>='
t_MULTIPLICACAO = r'\*'
t_OR = r'\|\|'
t_PONTOVIRG = r';'
t_VIRG = ','
t_IGUAL = '=='
t_MENORIGUAL = r'<='
t_MAIS = r'\+'
t_DIVISAO = r'/'
t_EXCLAMACAO = r'!'



def p_program(p):
    r'program ID ABREPAR '


def p_expressao():
    pass


parser = yacc.yacc(start='expr')

# ---------- MAIN ----------
if __name__ == "__main__":
    while True:
        expressao = input('> ')
        if not expressao:
            break

        resultado = parser.parse(expressao, lexer=lexer)
        if resultado:
            print(resultado)