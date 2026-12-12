from dataclasses import dataclass
from math import isfinite


@dataclass
class LagrangeResult:
    x_values: list[float]
    y_values: list[float]
    basis_polynomials: list[list[float]]
    coefficients: list[float]
    evaluation_point: float | None
    evaluation_result: float | None


def calculate_lagrange(
    points: list[tuple[float, float]],
    evaluation_point: float | None = None,
) -> LagrangeResult:

    if len(points) < 2:
        raise ValueError("Se necesitan al menos dos puntos.")

    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]

    if any(not isfinite(x) or not isfinite(y) for x, y in points):
        raise ValueError("Todos los puntos deben tener valores finitos.")

    if len(set(x_values)) != len(x_values):
        raise ValueError("Las coordenadas x no pueden repetirse.")

    if evaluation_point is not None and not isfinite(evaluation_point):
        raise ValueError("El punto de evaluación debe ser finito.")

    basis_polynomials = []
    coefficients = [0.0] * len(points)

    for i in range(len(points)):
        numerator = [1.0]
        denominator = 1.0

        for j in range(len(points)):
            if i == j:
                continue

            next_polynomial = [0.0] * (len(numerator) + 1)

            for k, coefficient in enumerate(numerator):
                next_polynomial[k] -= x_values[j] * coefficient
                next_polynomial[k + 1] += coefficient

            numerator = next_polynomial
            denominator *= x_values[i] - x_values[j]

        basis = [value / denominator for value in numerator]
        basis_polynomials.append(basis)

        for k, coefficient in enumerate(basis):
            coefficients[k] += y_values[i] * coefficient

    evaluation_result = None

    if evaluation_point is not None:
        evaluation_result = sum(
            y_values[i] * _evaluate_basis(
                evaluation_point, x_values, i
            )
            for i in range(len(points))
        )

    return LagrangeResult(
        x_values=x_values,
        y_values=y_values,
        basis_polynomials=basis_polynomials,
        coefficients=coefficients,
        evaluation_point=evaluation_point,
        evaluation_result=evaluation_result,
    )


def _evaluate_basis(
    x: float,
    x_values: list[float],
    index: int,
) -> float:

    result = 1.0

    for j in range(len(x_values)):
        if j != index:
            result *= (
                (x - x_values[j])
                / (x_values[index] - x_values[j])
            )

    return result
