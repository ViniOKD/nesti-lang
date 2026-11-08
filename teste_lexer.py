from nesti_lexer import Lexer


def testar(codigo):
    lexer = Lexer()
    lexer.input(codigo)

    print(f"\nCódigo: {codigo!r}")

    while True:
        token = lexer.token()

        if token is None:
            break

        print(
            f"tipo={token.type:<15} "
            f"valor={token.value!r:<15} "
            f"linha={token.lineno}"
        )


testar("int idade = 10;")
testar("bool ativo = true;")
testar("idade >= 18 && ativo")
testar("x = (10 + 2) * 3;")