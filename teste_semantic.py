
import argparse
from pathlib import Path

from nesti_lexer import Lexer
from nesti_parser import Parser
from nesti_simbolos import TabelaSimbolos
from nesti_semantico import AnalisadorSemantico


def analisar(codigo):
    lexer = Lexer()
    parser = Parser()

    ast = parser.parse(codigo, lexer)

    if lexer.tem_erro or parser.tem_erro or ast is None:
        return "ERRO LEXICO/SINTATICO", []

    tabela_global = TabelaSimbolos(
        pai=None,
        nivel=0
    )

    walker = AnalisadorSemantico(tabela_global)
    walker.visita(ast)

    if walker.erros:
        return "ERRO SEMANTICO", walker.erros

    return "VALIDO", []


def executar_testes(pasta):
    pasta = Path(pasta)

    if not pasta.is_dir():
        print(f"Pasta não encontrada: {pasta}")
        return

    arquivos = sorted(
        arquivo
        for arquivo in pasta.rglob("*.nesti")
        if arquivo.is_file()
    )

    if not arquivos:
        print(f"Nenhum arquivo .nesti encontrado em {pasta}")
        return

    resultados = {
        "VALIDO": 0,
        "ERRO SEMANTICO": 0,
        "ERRO LEXICO/SINTATICO": 0,
        "EXCECAO": 0
    }

    for indice, arquivo in enumerate(arquivos, start=1):
        print(f"\n{'=' * 60}")
        print(f"TESTE {indice}: {arquivo.relative_to(pasta)}")
        print("=" * 60)

        try:
            codigo = arquivo.read_text(encoding="utf-8")
            status, erros = analisar(codigo)

            resultados[status] += 1
            print(f"RESULTADO: {status}")

            for erro in erros:
                print(f"  - {erro}")

        except Exception as exc:
            resultados["EXCECAO"] += 1
            print("RESULTADO: EXCECAO")
            print(f"  {type(exc).__name__}: {exc}")

    print(f"\n{'=' * 60}")
    print("RESUMO")
    print("=" * 60)

    print(f"Total de arquivos:       {len(arquivos)}")
    print(f"Programas válidos:       {resultados['VALIDO']}")
    print(f"Erros semânticos:        {resultados['ERRO SEMANTICO']}")
    print(f"Erros léxicos/sintáticos:{resultados['ERRO LEXICO/SINTATICO']}")
    print(f"Exceções:                {resultados['EXCECAO']}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(
        description="Executa a análise semântica dos arquivos Nesti."
    )

    cli.add_argument(
        "pasta",
        nargs="?",
        default="testes",
        help="Pasta com arquivos .nesti (padrão: testes)"
    )

    args = cli.parse_args()
    executar_testes(args.pasta)
