import math

import pytest

from app.utils.expressions import parse_expression


@pytest.mark.parametrize(
    ("expression", "x", "expected"),
    [
        ("x^3 - x - 2", 2, 4),
        ("-2^2 + 2**3", 0, 4),
        ("2e-1 * X + .5", 2, 0.9),
        ("sqrt(abs(-x)) + sin(pi/2) + cos(0)", 4, 4),
        ("exp(log(e)) + log10(100) + tan(0)", 0, math.e + 2),
    ],
)
def test_sintaxis_admitida(expression, x, expected):
    assert parse_expression(expression)(x) == pytest.approx(expected)


@pytest.mark.parametrize(
    "expression",
    [
        "", "  ", "2x", "x // 2", "x % 2", "sqrt()", "sqrt(x, 2)", "0x10", "1e999", "2j", "nan",
        "x" * 201, "+".join(["x"] * 24), "-" * 16 + "x",
    ],
)
def test_expresiones_invalidas(expression):
    with pytest.raises(ValueError):
        parse_expression(expression)


@pytest.mark.parametrize(
    "expression",
    ["__import__('os')", "x.__class__", "open(x)", "(lambda: x)()", "x if x else 0", "x # comentario"],
)
def test_rechaza_construcciones_ajenas_a_las_matematicas(expression):
    with pytest.raises(ValueError):
        parse_expression(expression)


@pytest.mark.parametrize(
    ("expression", "x", "message"),
    [
        ("sqrt(x)", -1, "dominio"),
        ("log(x)", 0, "dominio"),
        ("x^0.5", -1, "dominio"),
        ("1/x", 0, "División por cero"),
        ("exp(x)", 1000, "Desbordamiento"),
        ("x*x", 1e308, "no finito"),
    ],
)
def test_errores_en_la_evaluacion(expression, x, message):
    with pytest.raises(ValueError, match=message):
        parse_expression(expression)(x)
