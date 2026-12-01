# Compilador Nesti

Trabalho prático de Compiladores (12037) – Profa. Valéria – DIN/CTC/UEM.

Compilador para a linguagem Nesti, escrito em Python com PLY. Realiza as análises léxica, sintática e semântica e gera código para a máquina MEPA.

## Equipe

- João Vitor Bidoia Angelo - RA139617
- Pedro Henrique Pereira da Silva - RA139781
- Vinicius Taguchi Okada - RA140064

## Instalação

Requer Python 3 e a biblioteca PLY:

```
pip install -r requirements.txt
```

No Windows, se `python` não encontrar o PLY, use `py` no lugar de `python`.

## Uso

O compilador aceita o código-fonte de duas formas:

```
python main.py arquivo.nesti      # arquivo como argumento
python main.py < arquivo.nesti    # entrada padrão
```

O código MEPA é impresso na saída padrão.

No PowerShell o `<` não funciona; use:

```
Get-Content arquivo.nesti | py main.py
```

Também é possível compilar todos os programas de uma pasta, indicando [OK] ou [ERRO] para cada um:

```
python main.py pasta
```

## Executando no interpretador MEPA

```
python main.py arquivo.nesti > saida.mepa
python mepa_py/mepa/mepa_pt.py --progfile saida.mepa
```

No PowerShell, o `>` grava em UTF-16 e o interpretador MEPA não lê esse formato. Use:

```
py main.py arquivo.nesti | Out-File -Encoding ascii saida.mepa
py mepa_py\mepa\mepa_pt.py --progfile saida.mepa
```

## Testes

Programas de teste em `teste-nesti/validos` e `teste-nesti/invalidos`. Para rodar todos:

```
python main.py teste-nesti
```