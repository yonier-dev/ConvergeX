"""Newton-Raphson: aproxima una raíz siguiendo la recta tangente a la curva.

En cada paso se traza la tangente en (xₙ, f(xₙ)) y se toma su corte con el eje x:

    xₙ₊₁ = xₙ − f(xₙ) / f′(xₙ)

El error estimado es la distancia entre dos aproximaciones consecutivas, |xₙ₊₁ − xₙ|.
A diferencia de la bisección, no hay un intervalo que garantice la convergencia.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

MAX_ITERATIONS = 1000

NewtonStopReason = Literal[
    "exact_root", "tolerance", "iteration_limit", "zero_slope", "invalid_step"
]


@dataclass
class NewtonIteration:
    iteration: int
    x: float
    function_value: float
    derivative_value: float
    next_x: float
    next_function_value: float
    estimated_error: float


@dataclass
class NewtonRaphsonResult:
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: NewtonStopReason
    history: list[NewtonIteration]


def validate_parameters(tolerance: float, max_iterations: int) -> None:
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("La tolerancia debe ser finita y mayor que cero.")
    if type(max_iterations) is not int or not 1 <= max_iterations <= MAX_ITERATIONS:
        raise ValueError(f"El máximo de iteraciones debe ser un entero entre 1 y {MAX_ITERATIONS}.")


def evaluate(function: Callable[[float], float], x: float, subject: str = "La función") -> float:
    value = function(x)
    if not math.isfinite(value):
        raise ValueError(f"{subject} debe tener un valor finito en x = {x:g}.")
    return value


def newton_raphson(
    function: Callable[[float], float],
    derivative: Callable[[float], float],
    x0: float,
    tolerance: float,
    max_iterations: int,
) -> NewtonRaphsonResult:
    if not math.isfinite(x0):
        raise ValueError("El valor inicial x₀ debe ser un número finito.")
    validate_parameters(tolerance, max_iterations)

    x = x0
    fx = evaluate(function, x)
    if fx == 0:
        return NewtonRaphsonResult(x, fx, 0, 0, True, "exact_root", [])

    history: list[NewtonIteration] = []
    reason: NewtonStopReason = "iteration_limit"
    for iteration in range(1, max_iterations + 1):
        # Los fallos en el primer paso se informan como error de los datos de entrada (422).
        # En pasos posteriores se devuelve el historial para que se vea dónde falló.
        first_step = not history
        try:
            dfx = evaluate(derivative, x, "La derivada")
        except ValueError:
            if first_step:
                raise
            reason = "invalid_step"
            break

        if dfx == 0:
            if first_step:
                raise ValueError(
                    f"La derivada se anula en x₀ = {x:g}. La tangente es horizontal y no corta "
                    "el eje x. Elige otro valor inicial."
                )
            reason = "zero_slope"
            break

        next_x = x - fx / dfx
        try:
            if not math.isfinite(next_x):
                raise ValueError("La nueva aproximación no es un número finito.")
            next_fx = evaluate(function, next_x)
        except ValueError as exc:
            if first_step:
                raise ValueError(
                    f"La primera iteración lleva a x₁ = {next_x:g}, fuera del dominio o del rango "
                    "numérico de la función. Elige un valor inicial más cercano a la raíz."
                ) from exc
            reason = "invalid_step"
            break

        error = abs(next_x - x)
        history.append(NewtonIteration(iteration, x, fx, dfx, next_x, next_fx, error))
        x, fx = next_x, next_fx

        if fx == 0:
            reason = "exact_root"
            break
        if error <= tolerance:
            reason = "tolerance"
            break

    return NewtonRaphsonResult(
        root=x,
        function_value=fx,
        iterations=len(history),
        estimated_error=history[-1].estimated_error,
        converged=reason in ("exact_root", "tolerance"),
        reason=reason,
        history=history,
    )
