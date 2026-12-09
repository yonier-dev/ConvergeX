"""Intérprete de expresiones reales con una lista cerrada de operaciones."""

import ast
import math
import operator
import re
from collections.abc import Callable

MAX_EXPRESSION_LENGTH = 200
MAX_NODES = 64
MAX_DEPTH = 16

_CHARACTERS = re.compile(r"[a-z0-9+*/^(). \t-]+")
_DECIMAL = re.compile(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?")
_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: math.pow,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_CONSTANTS = {"pi": math.pi, "e": math.e}
_FUNCTIONS = {
    "abs": abs,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "log": math.log,
    "log10": math.log10,
}


def _validate(node: ast.expr, source: str, depth: int = 1) -> None:
    if depth > MAX_DEPTH:
        raise ValueError("La expresión está demasiado anidada.")
    match node:
        case ast.Constant(value=value) if type(value) in (int, float):
            literal = ast.get_source_segment(source, node)
            if literal and _DECIMAL.fullmatch(literal) and math.isfinite(float(value)):
                return
            raise ValueError("Usa únicamente números decimales finitos.")
        case ast.Name(id=name) if name == "x" or name in _CONSTANTS:
            return
        case ast.BinOp(left=left, op=op, right=right) if type(op) in _BINARY:
            _validate(left, source, depth + 1)
            _validate(right, source, depth + 1)
        case ast.UnaryOp(op=op, operand=operand) if type(op) in _UNARY:
            _validate(operand, source, depth + 1)
        case ast.Call(func=ast.Name(id=name), args=[arg], keywords=[]) if name in _FUNCTIONS:
            _validate(arg, source, depth + 1)
        case _:
            raise ValueError("La expresión contiene un nombre o una operación no permitidos.")


def _finite(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError("La expresión produjo un valor no finito.")
    return value


def _calculate(node: ast.expr, x: float) -> float:
    match node:
        case ast.Constant(value=value):
            return float(value)
        case ast.Name(id=name):
            return x if name == "x" else _CONSTANTS[name]
        case ast.BinOp(left=left, op=op, right=right):
            return _finite(_BINARY[type(op)](_calculate(left, x), _calculate(right, x)))
        case ast.UnaryOp(op=op, operand=operand):
            return _UNARY[type(op)](_calculate(operand, x))
        case ast.Call(func=ast.Name(id=name), args=[arg]):
            return _finite(_FUNCTIONS[name](_calculate(arg, x)))
        case _:
            raise AssertionError("El nodo debe validarse antes de calcular.")


def parse_expression(expression: str) -> Callable[[float], float]:
    """Devuelve una función real de x a partir de una expresión validada."""
    if not 1 <= len(expression) <= MAX_EXPRESSION_LENGTH:
        raise ValueError(f"Ingresa una expresión de hasta {MAX_EXPRESSION_LENGTH} caracteres.")
    source = expression.strip().lower()
    if not _CHARACTERS.fullmatch(source):
        raise ValueError("La expresión está vacía o contiene caracteres no permitidos.")
    source = source.replace("^", "**")
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError as exc:
        raise ValueError("La expresión tiene una sintaxis inválida. Usa * para multiplicar.") from exc

    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ValueError("La expresión contiene demasiadas operaciones.")
    _validate(tree.body, source)

    def function(x: float) -> float:
        _finite(x)
        try:
            return _calculate(tree.body, x)
        except ZeroDivisionError as exc:
            raise ValueError(f"División por cero en x = {x:g}.") from exc
        except OverflowError as exc:
            raise ValueError(f"Desbordamiento numérico en x = {x:g}.") from exc
        except ValueError as exc:
            raise ValueError(
                f"La función está fuera de su dominio o produjo un valor no finito en x = {x:g}."
            ) from exc

    return function
