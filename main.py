import sys
from contextlib import redirect_stdout
from pathlib import Path

from nesti_gerador import GeradorCodigoMEPA
from nesti_lexer import Lexer
from nesti_parser import Parser
from nesti_semantico import AnalisadorSemantico
from nesti_simbolos import TabelaSimbolos


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python main.py arquivo.nesti")

    arquivo = Path(sys.argv[1])
    try:
        fonte = arquivo.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as erro:
        raise SystemExit(f"Erro ao ler {arquivo}: {erro}")

    with redirect_stdout(sys.stderr):
        lexer = Lexer()
        parser = Parser()
        ast = parser.parse(fonte, lexer)

    if ast is None or lexer.tem_erro or parser.tem_erro:
        raise SystemExit(1)

    tabela = TabelaSimbolos()
    semantico = AnalisadorSemantico(tabela)
    semantico.visita(ast)

    if semantico.erros:
        raise SystemExit("\n".join(semantico.erros))

    try:
        instrucoes = GeradorCodigoMEPA(tabela).inicializa(ast)
    except NotImplementedError as erro:
        raise SystemExit(f"Geração MEPA ainda incompleta: {erro}")

    print("\n".join(instrucoes))


if __name__ == "__main__":
    main()