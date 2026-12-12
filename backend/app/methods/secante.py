"""Secante: aproxima una raíz con la recta que une las dos últimas aproximaciones.

Es Newton-Raphson sin derivada: la pendiente de la tangente se reemplaza por la
pendiente entre (xₙ₋₁, f(xₙ₋₁)) y (xₙ, f(xₙ)):

    xₙ₊₁ = xₙ − f(xₙ) · (xₙ − xₙ₋₁) / (f(xₙ) − f(xₙ₋₁))

Necesita dos valores iniciales, x₀ y x₁, que no tienen que encerrar la raíz.
El error estimado es |xₙ₊₁ − xₙ|.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from app.methods.newton_raphson import evaluate, validate_parameters

SecantStopReason = Literal[
    "exact_root", "tolerance", "iteration_limit", "zero_slope", "invalid_step"
]


@dataclass
class SecantIteration:
    iteration: int
    previous_x: float
    x: float
    previous_function_value: float
    function_value: float
    next_x: float
    next_function_value: float
    estimated_error: float


@dataclass
class SecantResult:
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: SecantStopReason
    history: list[SecantIteration]


def secant(
    function: Callable[[float], float],
    x0: float,
    x1: float,
    tolerance: float,
    max_iterations: int,
) -> SecantResult:
    if not (math.isfinite(x0) and math.isfinite(x1)):
        raise ValueError("Los valores iniciales x₀ y x₁ deben ser números finitos.")
    if x0 == x1:
        raise ValueError("Los valores iniciales x₀ y x₁ deben ser distintos.")
    validate_parameters(tolerance, max_iterations)

    previous_x, x = x0, x1
    previous_fx = evaluate(function, previous_x)
    if previous_fx == 0:
        return SecantResult(previous_x, previous_fx, 0, 0, True, "exact_root", [])
    fx = evaluate(function, x)
    if fx == 0:
        return SecantResult(x, fx, 0, 0, True, "exact_root", [])

    history: list[SecantIteration] = []
    reason: SecantStopReason = "iteration_limit"
    for iteration in range(1, max_iterations + 1):
        first_step = not history
        difference = fx - previous_fx
        if difference == 0:
            if first_step:
                raise ValueError(
                    "f(x₀) y f(x₁) son iguales. La recta secante es horizontal y no corta "
                    "el eje x. Elige otros valores iniciales."
                )
            reason = "zero_slope"
            break

        next_x = x - fx * (x - previous_x) / difference
        try:
            if not math.isfinite(next_x):
                raise ValueError("La nueva aproximación no es un número finito.")
            next_fx = evaluate(function, next_x)
        except ValueError as exc:
            if first_step:
                raise ValueError(
                    f"La primera iteración lleva a x₂ = {next_x:g}, fuera del dominio o del rango "
                    "numérico de la función. Elige valores iniciales más cercanos a la raíz."
                ) from exc
            reason = "invalid_step"
            break

        error = abs(next_x - x)
        history.append(
            SecantIteration(iteration, previous_x, x, previous_fx, fx, next_x, next_fx, error)
        )
        previous_x, previous_fx = x, fx
        x, fx = next_x, next_fx

        if fx == 0:
            reason = "exact_root"
            break
        if error <= tolerance:
            reason = "tolerance"
            break

    return SecantResult(
        root=x,
        function_value=fx,
        iterations=len(history),
        estimated_error=history[-1].estimated_error,
        converged=reason in ("exact_root", "tolerance"),
        reason=reason,
        history=history,
    )
