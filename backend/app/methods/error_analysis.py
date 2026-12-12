"""Cálculos de error verdadero, cambio entre iteraciones y cota de bisección."""

import math
from typing import Literal

ErrorKind = Literal[
    "absolute", "relative", "percentage", "approx_absolute", "approx_relative", "bound"
]


def absolute_difference(reference: float, approximation: float) -> float:
    return abs(reference - approximation)


def interval_midpoint(a: float, b: float) -> float:
    width = b - a
    return a + width / 2 if math.isfinite(width) else a / 2 + b / 2


def midpoint_bound(a: float, b: float, midpoint: float) -> float:
    return max(midpoint - a, b - midpoint)


def calculate_error(kind: ErrorKind, first: float, second: float, bracket_confirmed: bool):
    if kind == "bound":
        if first >= second:
            raise ValueError("El extremo inferior debe ser menor que el superior.")
        if not bracket_confirmed:
            raise ValueError("La cota requiere un intervalo que contenga una raíz.")
        midpoint = interval_midpoint(first, second)
        result = midpoint_bound(first, second, midpoint)
        return {
            "formula": "|raíz − m| ≤ máx(m − a, b − m), con m = (a + b) / 2",
            "substitution": (
                f"m = ({first} + {second}) / 2 ≈ {midpoint}. "
                f"Cota = máx(({midpoint}) − ({first}), ({second}) − ({midpoint}))"
            ),
            "result": result,
        }

    approximate = kind in ("approx_absolute", "approx_relative")
    left, right = ("xₖ", "xₖ₋₁") if approximate else ("valor verdadero", "aproximación")
    denominator = second if approximate else first
    denominator_label = "xₖ" if approximate else "valor verdadero"
    formula = f"|{left} − {right}|"
    x, y = (second, first) if approximate else (first, second)
    substitution = f"|({x}) − ({y})|"
    result = absolute_difference(x, y)

    if kind in ("relative", "percentage", "approx_relative"):
        if denominator == 0:
            raise ValueError(f"El error relativo no está definido cuando {denominator_label} es cero.")
        formula += f" / |{denominator_label}|"
        substitution += f" / |{denominator}|"
        result /= abs(denominator)
        if kind == "percentage":
            formula = f"({formula}) × 100 %"
            substitution = f"({substitution}) × 100 %"
            result *= 100

    if not math.isfinite(result):
        raise ValueError("El resultado excede el rango numérico disponible.")
    return {"formula": formula, "substitution": substitution, "result": result}
