
import sys
from contextlib import redirect_stdout
from pathlib import Path

from nesti_gerador import GeradorCodigoMEPA
from nesti_lexer import Lexer
from nesti_parser import Parser
from nesti_semantico import AnalisadorSemantico
from nesti_simbolos import TabelaSimbolos


def compila(fonte):
    with redirect_stdout(sys.stderr):
        lexer = Lexer()
        parser = Parser()
        ast = parser.parse(fonte, lexer)

    if ast is None or lexer.tem_erro or parser.tem_erro:
        raise ValueError("Erro sintático ou léxico")

    tabela = TabelaSimbolos()
    semantico = AnalisadorSemantico(tabela)
    semantico.visita(ast)

    if semantico.erros:
        raise ValueError("\n".join(semantico.erros))

    try:
        return GeradorCodigoMEPA(tabela).inicializa(ast)
    except NotImplementedError as erro:
        raise ValueError(f"Geração MEPA ainda incompleta: {erro}")


def executa_diretorio(diretorio):
    arquivos = sorted(diretorio.rglob("*.nesti"))

    if not arquivos:
        raise SystemExit(f"Nenhum arquivo .nesti encontrado em {diretorio}")

    falhas = 0

    for arquivo in arquivos:
        print(f"\n===== {arquivo} =====")

        try:
            fonte = arquivo.read_text(encoding="utf-8-sig")
            instrucoes = compila(fonte)
            print("\n".join(instrucoes))
            print("[OK]", file=sys.stderr)

        except (OSError, UnicodeError, ValueError) as erro:
            falhas += 1
            print(f"[ERRO] {arquivo}: {erro}", file=sys.stderr)

    print(
        f"\nResultado: {len(arquivos) - falhas}/{len(arquivos)} testes passaram",
        file=sys.stderr
    )

    if falhas:
        raise SystemExit(1)


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Uso: python main.py [arquivo.nesti | diretorio]")

    if len(sys.argv) == 2 and sys.argv[1] != "-":
        caminho = Path(sys.argv[1])

        if caminho.is_dir():
            executa_diretorio(caminho)
            return

        try:
            fonte = caminho.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as erro:
            raise SystemExit(f"Erro ao ler {caminho}: {erro}")
    else:
        fonte = sys.stdin.read()

    try:
        instrucoes = compila(fonte)
    except ValueError as erro:
        raise SystemExit(str(erro))

    print("\n".join(instrucoes))

if __name__ == "__main__":
    main()
