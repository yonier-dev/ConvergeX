"""Catálogo de funciones reales reutilizable por las rutas y los métodos."""

import math
from collections.abc import Callable
from dataclasses import dataclass

SAMPLE_COUNT = 401


@dataclass(frozen=True)
class FunctionFamily:
    name: str
    formula: str
    coefficients: dict[str, float]
    interval: tuple[float, float]
    evaluate: Callable[..., float]
    domain_start: float | None = None
    # Derivada exacta f'(x) para Newton-Raphson. Usa los mismos coeficientes que evaluate.
    derivative: Callable[..., float] | None = None
    derivative_formula: str = ""

    def _values(self, coefficients: dict[str, float]) -> tuple[float, ...]:
        if coefficients.keys() != self.coefficients.keys():
            expected = ", ".join(key.removeprefix("coefficient_") for key in self.coefficients)
            raise ValueError(f"La familia {self.name.lower()} requiere los coeficientes {expected}.")
        values = tuple(coefficients[key] for key in self.coefficients)
        try:
            valid = all(type(value) in (int, float) and math.isfinite(value) for value in values)
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("Los coeficientes deben ser números finitos.")
        return values

    def _wrap(
        self, evaluate: Callable[..., float], values: tuple[float, ...], subject: str
    ) -> Callable[[float], float]:
        def function(x: float) -> float:
            if not math.isfinite(x):
                raise ValueError("x debe ser un número finito.")
            if self.domain_start is not None and x <= self.domain_start:
                raise ValueError(f"La función {self.name.lower()} solo está definida para x > {self.domain_start:g}.")
            try:
                result = evaluate(x, *values)
            except (OverflowError, ValueError, ZeroDivisionError) as exc:
                raise ValueError(f"Desbordamiento numérico al evaluar la {subject} en x = {x:g}.") from exc
            if not math.isfinite(result):
                raise ValueError(f"La {subject} produjo un valor no finito en x = {x:g}.")
            return result

        return function

    def bind(self, coefficients: dict[str, float]) -> Callable[[float], float]:
        return self._wrap(self.evaluate, self._values(coefficients), "función")

    def bind_derivative(self, coefficients: dict[str, float]) -> Callable[[float], float]:
        if self.derivative is None:
            raise ValueError(f"La familia {self.name.lower()} no tiene derivada definida.")
        return self._wrap(self.derivative, self._values(coefficients), "derivada")


FAMILIES = {
    "quadratic": FunctionFamily(
        "Cuadrática", "a·x² + b·x + c",
        {"coefficient_a": 1, "coefficient_b": 0, "coefficient_c": -4}, (0, 3),
        lambda x, a, b, c: (a * x + b) * x + c,
        derivative=lambda x, a, b, c: 2 * a * x + b,
        derivative_formula="2·a·x + b",
    ),
    "cubic": FunctionFamily(
        "Cúbica", "a·x³ + b·x² + c·x + d",
        {"coefficient_a": 1, "coefficient_b": 0, "coefficient_c": -1, "coefficient_d": -2}, (1, 2),
        lambda x, a, b, c, d: ((a * x + b) * x + c) * x + d,
        derivative=lambda x, a, b, c, d: (3 * a * x + 2 * b) * x + c,
        derivative_formula="3·a·x² + 2·b·x + c",
    ),
    "exponential": FunctionFamily(
        "Exponencial", "a·e^(b·x) + c",
        {"coefficient_a": 1, "coefficient_b": 1, "coefficient_c": -3}, (0, 2),
        lambda x, a, b, c: a * math.exp(b * x) + c if a else c,
        derivative=lambda x, a, b, c: a * b * math.exp(b * x) if a and b else 0.0,
        derivative_formula="a·b·e^(b·x)",
    ),
    "logarithmic": FunctionFamily(
        "Logarítmica", "a·ln(x) + b",
        {"coefficient_a": 1, "coefficient_b": -1}, (0.5, 4),
        lambda x, a, b: a * math.log(x) + b, domain_start=0,
        derivative=lambda x, a, b: a / x,
        derivative_formula="a / x",
    ),
    "trigonometric": FunctionFamily(
        "Trigonométrica", "a·sin(b·x) + c",
        {"coefficient_a": 1, "coefficient_b": 1, "coefficient_c": -0.5}, (0, 1.5),
        lambda x, a, b, c: a * math.sin(b * x) + c if a else c,
        derivative=lambda x, a, b, c: a * b * math.cos(b * x) if a and b else 0.0,
        derivative_formula="a·b·cos(b·x)",
    ),
}


def _family(identifier: str) -> FunctionFamily:
    try:
        return FAMILIES[identifier]
    except KeyError as exc:
        raise ValueError("Selecciona una familia de funciones disponible.") from exc


def family_function(identifier: str, coefficients: dict[str, float]) -> Callable[[float], float]:
    return _family(identifier).bind(coefficients)


def family_derivative(identifier: str, coefficients: dict[str, float]) -> Callable[[float], float]:
    return _family(identifier).bind_derivative(coefficients)


def sample_function(
    function: Callable[[float], float], lower: float, upper: float
) -> tuple[list[float], list[float | None], list[float | None]]:
    """Muestrea el intervalo y un margen visual. None representa un punto inválido."""
    if not (math.isfinite(lower) and math.isfinite(upper) and lower < upper):
        raise ValueError("El extremo inferior debe ser finito y menor que el extremo superior.")

    def sample(x: float) -> float | None:
        try:
            value = function(x)
            return value if math.isfinite(value) else None
        except (ValueError, ArithmeticError):
            return None

    # Multiplicar antes de restar mantiene el margen finito en intervalos muy amplios.
    padding = upper * 0.18 - lower * 0.18
    start = lower - padding if math.isfinite(lower - padding) else lower
    stop = upper + padding if math.isfinite(upper + padding) else upper
    x_values = []
    for index in range(SAMPLE_COUNT):
        fraction = index / (SAMPLE_COUNT - 1)
        x = start * (1 - fraction) + stop * fraction
        x_values.append(max(start, min(stop, x)))
    y_values = [sample(x) for x in x_values]
    return x_values, y_values, [sample(lower), sample(upper)]
