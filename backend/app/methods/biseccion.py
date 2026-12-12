"""Bisección para funciones reales continuas en el intervalo de búsqueda."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from app.methods.error_analysis import interval_midpoint, midpoint_bound

MAX_ITERATIONS = 1000

StopReason = Literal["exact_root", "tolerance", "iteration_limit", "precision_limit"]


@dataclass
class Iteration:
    iteration: int
    a: float
    b: float
    midpoint: float
    function_value: float
    estimated_error: float


@dataclass
class BisectionResult:
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: StopReason
    history: list[Iteration]


def _sample(function: Callable[[float], float], x: float) -> float:
    value = function(x)
    if not math.isfinite(value):
        raise ValueError(f"La función debe tener un valor finito en x = {x:g}.")
    return value


def bisection(
    function: Callable[[float], float],
    a: float,
    b: float,
    tolerance: float,
    max_iterations: int,
) -> BisectionResult:
    """Acota el error por la mayor distancia del punto medio a los extremos."""
    if not (math.isfinite(a) and math.isfinite(b) and a < b):
        raise ValueError("El extremo inferior a debe ser finito y menor que el extremo superior b.")
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("La tolerancia debe ser finita y mayor que cero.")
    if type(max_iterations) is not int or not 1 <= max_iterations <= MAX_ITERATIONS:
        raise ValueError(f"El máximo de iteraciones debe ser un entero entre 1 y {MAX_ITERATIONS}.")

    fa = _sample(function, a)
    if fa == 0:
        return BisectionResult(a, fa, 0, 0, True, "exact_root", [])
    fb = _sample(function, b)
    if fb == 0:
        return BisectionResult(b, fb, 0, 0, True, "exact_root", [])
    if (fa < 0) == (fb < 0):
        raise ValueError("f(a) y f(b) tienen el mismo signo. Elige un intervalo con cambio de signo.")

    history: list[Iteration] = []
    reason: StopReason = "iteration_limit"
    for iteration in range(1, max_iterations + 1):
        midpoint = interval_midpoint(a, b)
        value = _sample(function, midpoint)
        error = 0 if value == 0 else midpoint_bound(a, b, midpoint)
        history.append(Iteration(iteration, a, b, midpoint, value, error))

        if value == 0:
            reason = "exact_root"
            break
        if error <= tolerance:
            reason = "tolerance"
            break
        if midpoint == a or midpoint == b:
            reason = "precision_limit"
            break

        if (fa < 0) == (value < 0):
            a, fa = midpoint, value
        else:
            b = midpoint

    return BisectionResult(
        root=midpoint,
        function_value=value,
        iterations=len(history),
        estimated_error=error,
        converged=reason in ("exact_root", "tolerance"),
        reason=reason,
        history=history,
    )
