"""Interpolación de Newton mediante diferencias divididas."""

import math
from dataclasses import dataclass


@dataclass
class DividedDifferencesResult:
    x_values: list[float]
    table: list[list[float | None]]
    coefficients: list[float]


def calculate_divided_differences(
    points: list[tuple[float, float]]
) -> DividedDifferencesResult:

    n = len(points)

    if n < 2:
        raise ValueError("Se necesitan al menos dos puntos.")

    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]

    # Validar coordenadas
    for x, y in points:
        if not (
            math.isfinite(x) and math.isfinite(y)
        ):
            raise ValueError("Las coordenadas deben ser números finitos.")

    # Los valores de x deben ser diferentes
    if len(set(x_values)) != n:
        raise ValueError("Los valores de x deben ser diferentes.")

    # Crear tabla triangular
    table = [[None] * n for _ in range(n)]

    # Primera columna: valores de f(x)
    for i in range(n):
        table[i][0] = float(y_values[i])

    # Calcular diferencias divididas
    for j in range(1, n):
        for i in range(n - j):

            numerator = table[i + 1][j - 1] - table[i][j - 1]
            denominator = x_values[i + j] - x_values[i]

            if not math.isfinite(denominator) or denominator == 0:
                raise ValueError("No se puede calcular la diferencia dividida.")

            value = numerator / denominator

            if not math.isfinite(value):
                raise ValueError("Se produjo un resultado numérico no finito.")

            table[i][j] = value

    # Los coeficientes son la primera fila de la tabla
    coefficients = [table[0][j] for j in range(n)]

    return DividedDifferencesResult(
        x_values=[float(x) for x in x_values],
        table=table,
        coefficients=coefficients
    )


def evaluate_newton(
    x: float,
    x_values: list[float],
    coefficients: list[float]
) -> float:

    if not math.isfinite(x):
        raise ValueError("El valor de x debe ser finito.")

    if not coefficients or len(x_values) != len(coefficients):
        raise ValueError("Los datos del polinomio no son válidos.")

    result = coefficients[0]
    product = 1.0

    for i in range(1, len(coefficients)):
        product *= x - x_values[i - 1]
        result += coefficients[i] * product

    if not math.isfinite(result):
        raise ValueError("La evaluación produjo un resultado no finito.")

    return result