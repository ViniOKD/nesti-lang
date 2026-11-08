from pprint import pprint

from nesti_parser import Parser
from nesti_lexer import Lexer


def testar(nome, codigo, esperado):
    print(f"\n--- {nome} ---")
    print(codigo)

    parser = Parser()
    lexer = Lexer()

    resultado = parser.parse(codigo, lexer)

    sucesso = resultado is not None and not parser.tem_erro

    print(f"Resultado esperado: {'válido' if esperado else 'inválido'}")
    print(f"Resultado obtido:  {'válido' if sucesso else 'inválido'}")

    if resultado is not None:
        pprint(resultado)

    assert sucesso == esperado, f"Teste falhou: {nome}"


programa_simples = """
program teste {
    int idade = 20;
    bool ativo = true;

    print(idade, ativo);
}
"""

programa_funcoes = """
program calculadora {
    int resultado;

    fun soma(int a, int b) -> int {
        return a + b;
    }

    resultado = soma(2, 3);
    print(resultado);
}
"""

programa_controle = """
program controle {
    int x = 0;

    while (x < 3) {
        if (x == 1) {
            print(x);
        } else {
            print(x + 10);
        }

        x = x + 1;
    }
}
"""

programa_invalido = """
program erro {
    int x = ;
}
"""


testar("Programa simples", programa_simples, True)
testar("Função e chamada", programa_funcoes, True)
testar("If e while", programa_controle, True)
testar("Programa inválido", programa_invalido, False)

print("\nTodos os testes foram executados.")