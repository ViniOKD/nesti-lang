import ply.lex as lex

class Lexer:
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


    simbolos = ('ABREPAR', 'FECHAPAR', 'ABRECHAVE', 'FECHACHAVE', 'SETATIPO', 'DIFERENTE', 'MAIOR',
                'MENOS', 'AND', 'ATRIB', 'MENOR', 'MAIORIGUAL', 'MULTIPLICACAO', 'OR', 'PONTOVIRG',
                'IGUAL', 'MENORIGUAL', 'MAIS', 'DIVISAO', 'NEGACAO', 'VIRG', 'ID', 'NUM')

    tokens = simbolos + tuple(reservadas.values())



    t_ABREPAR = r'\('
    t_FECHAPAR = r'\)'
    t_ABRECHAVE = r'\{'
    t_FECHACHAVE = r'\}'
    t_SETATIPO = r'->'

    t_DIFERENTE = r'!='
    t_MAIORIGUAL = r'>='
    t_MENORIGUAL = r'<='
    t_IGUAL = r'=='
    t_AND = r'&&'
    t_OR = r'\|\|'

    t_MAIOR = r'>'
    t_MENOR = r'<'
    t_ATRIB = r'='
    t_NEGACAO = r'!'

    t_MENOS = r'-'
    t_MAIS = r'\+'
    t_MULTIPLICACAO = r'\*'
    t_DIVISAO = r'/'
    t_PONTOVIRG = r';'
    t_VIRG = r','

    t_ignore = ' \t'

    def __init__(self):
        self.tem_erro = False
        self.lexer = lex.lex(module=self)


    def t_NUM(self, t):
        r'[0-9]+'
        t.value = int(t.value)
        return t


    def t_ID(self, t):
        r'[a-zA-Z][a-zA-Z0-9_]*'
        t.type = self.reservadas.get(t.value, 'ID')
        return t
    
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    def t_COMMENT(self, t):
        r'//[^\n]*'
        pass

    def t_error(self, t):
        self.tem_erro = True
        print(f"ERRO LÉXICO na linha {t.lineno}: símbolo ilegal {t.value[0]!r}")
        t.lexer.skip(1)

    def input(self, data):
        self.tem_erro = False
        self.lexer.lineno = 1
        self.lexer.input(data)

    # Retorna próximo token
    def token(self):
        return self.lexer.token()


lexer = Lexer()

if __name__ == "__main__":
    lexer = Lexer()
    while True:
        texto = input('')
        if not texto:
            break

        lexer.input(texto)

        while token := lexer.token():
            print(token)