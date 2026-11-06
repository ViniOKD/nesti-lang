import ply.lex as lex
import ply.yacc as yacc


reservadas = {
    'program': 'PROGRAM',
    'int': 'INT',
    'if' : 'IF',
    'return': 'RETURN',
    'true': 'TRUE',
    'fun': 'FUN',
    'bool': 'BOOL',
    'else': 'ELSE',
    'read': 'READ',
    'false': 'FALSE',
    'void': 'VOID',
    'while': 'WHILE',
    'print': 'PRINT'
}


simbolos = ('ABREPAR', 'FECHARPAR', 'ABRECHAVE', 'FECHACHAVE', 'SETATIPO', 'DIFERENTE', 'MAIOR',
            'MENOS', 'AND', 'ATRIB', 'MENOR', 'MAIORIGUAL', 'MULTIPLICACAO', 'OR', 'PONTOVIRG',
            'IGUAL', 'MENORIGUAL', 'MAIS', 'DIVISAO', 'EXCLAMACAO')

tokens = simbolos + reservadas.value()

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

def p_declaracoes_variaveis(p):
    r'ID : ID = expressao'
    pass


def p_declaracoes_funcoes(p):
    pass

def p_comandos(p):
    pass

def p_comando_vazio(p):
    pass


def p_expressao():
    pass




def t_termo(t):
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