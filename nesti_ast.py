from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from nesti_simbolos import Simbolo

class Tipo(Enum):
    INT = "int"
    BOOL = "bool"
    VOID = "void"

TipoVariavel = Literal[Tipo.INT, Tipo.BOOL]
TipoRetorno = Literal[Tipo.INT, Tipo.BOOL, Tipo.VOID]

@dataclass
class No:
    linha: int = field(kw_only=True)

@dataclass
class Cmd(No):
    pass

# Programa
@dataclass
class Programa(No):
    nome: Id
    escopo: Escopo

@dataclass
class Escopo(No):
    declaracoes_variaveis : list[DeclaracaoVariavel]
    declaracoes_funcoes : list[DeclaracaoFuncao]
    comandos: list[Cmd]

# Declaracoes
@dataclass
class DeclaracaoFuncao(No):
    nome: Id
    parametros: list[Parametro]
    tipo_retorno: TipoRetorno
    escopo: Escopo
    simbolo: "Simbolo | None" = field(default=None, kw_only=True, repr=False)

@dataclass
class DeclaracaoVariavel(No):
    nome: Id
    tipo: TipoVariavel
    inicializacao : Expr | None = None
    simbolo: "Simbolo | None" = field(default=None, kw_only=True, repr=False)


@dataclass
class Atribuicao(Cmd):
    variavel: Variavel
    valor: Expr

@dataclass
class If(Cmd):
    condicao: Expr
    then: list[Cmd]
    else_cmds: list[Cmd] | None = None

@dataclass
class While(Cmd):
    condicao: Expr
    comandos: list[Cmd]

@dataclass
class Return(Cmd):
    valor: Expr | None = None

@dataclass
class Read(Cmd):
    variaveis: list[Variavel]

@dataclass
class Print(Cmd):
    expressoes: list[Expr]

@dataclass
class CallCmd(Cmd):
    call: CallExpr

@dataclass
class Expr(No):
    pass

@dataclass
class LiteralBoolean(Expr):
    valor: bool

@dataclass
class Variavel(Expr):
    nome: Id
    simbolo: "Simbolo | None" = field(default=None, kw_only=True, repr=False)

@dataclass
class OperacaoUnaria(Expr):
    operador: Literal["-", "!"] 
    operando: Expr

@dataclass # dar uma verificada
class OperacaoBinaria(Expr):
    operador: Literal['+', '-', '*', '/', '<', '<=', '>', '>=' , '==', '!=', '&&', '||']
    esquerda: Expr
    direita: Expr

@dataclass
class CallExpr(Expr):
    nome: Id
    args: list[Expr]
    simbolo: "Simbolo | None" = field(default=None, kw_only=True, repr=False)

@dataclass
class Id(No):
    nome: str

@dataclass 
class Num(Expr):
    valor: int

@dataclass
class Parametro(No):
    nome: Id
    tipo: TipoVariavel
    simbolo: "Simbolo | None" = field(default=None, kw_only=True, repr=False)