"""Aproximación de funciones reales mediante polinomios de Taylor y análisis de error."""

import math
from collections.abc import Callable
from dataclasses import dataclass

from app.methods.error_analysis import absolute_difference

MAX_TAYLOR_ORDER = 20
TAYLOR_SAMPLE_COUNT = 401


def _clean_zero(value: float) -> float:
    return 0.0 if value == 0.0 else float(value)


def _ensure_finite(value: float, label: str = "resultado") -> float:
    if not math.isfinite(value):
        raise ValueError(f"Desbordamiento numérico al calcular {label}.")
    return _clean_zero(value)


def _sin_cycle(order: int, sin_val: float, cos_val: float) -> float:
    remainder = order % 4
    if remainder == 0:
        return sin_val
    if remainder == 1:
        return cos_val
    if remainder == 2:
        return -sin_val
    return -cos_val


def _cos_cycle(order: int, sin_val: float, cos_val: float) -> float:
    remainder = order % 4
    if remainder == 0:
        return cos_val
    if remainder == 1:
        return -sin_val
    if remainder == 2:
        return -cos_val
    return sin_val


def _max_abs_sin(u_min: float, u_max: float) -> float:
    if math.ceil(u_min / math.pi - 0.5) <= math.floor(u_max / math.pi - 0.5):
        return 1.0
    return max(abs(math.sin(u_min)), abs(math.sin(u_max)))


def _max_abs_cos(u_min: float, u_max: float) -> float:
    if math.ceil(u_min / math.pi) <= math.floor(u_max / math.pi):
        return 1.0
    return max(abs(math.cos(u_min)), abs(math.cos(u_max)))


@dataclass(frozen=True)
class TaylorFamily:
    name: str
    formula: str
    coefficients: dict[str, float]
    center: float
    evaluation_point: float
    order: int
    domain_start: float | None = None


@dataclass
class TaylorTerm:
    order: int
    derivative: float
    coefficient: float
    term_value: float
    partial_sum: float
    absolute_error: float
    approximate_error: float | None


@dataclass
class TaylorCurve:
    order: int
    y: list[float | None]


@dataclass
class TaylorPlotData:
    x: list[float]
    exact_y: list[float | None]
    taylor_y: list[float | None]
    intermediate_curves: list[TaylorCurve]
    center_value: float


@dataclass
class TaylorResult:
    family: str
    center: float
    evaluation_point: float
    order: int
    exact_value: float
    approximation: float
    absolute_error: float
    relative_error: float | None
    relative_error_percent: float | None
    truncation_error_bound: float
    coefficients: list[float]
    terms: list[TaylorTerm]
    plot: TaylorPlotData


TAYLOR_FAMILIES: dict[str, TaylorFamily] = {
    "exponential": TaylorFamily(
        name="Exponencial",
        formula="a·e^(b·x) + c",
        coefficients={"coefficient_a": 1.0, "coefficient_b": 1.0, "coefficient_c": 0.0},
        center=0.0,
        evaluation_point=1.0,
        order=4,
    ),
    "trigonometric": TaylorFamily(
        name="Trigonométrica (seno)",
        formula="a·sin(b·x) + c",
        coefficients={"coefficient_a": 1.0, "coefficient_b": 1.0, "coefficient_c": 0.0},
        center=0.0,
        evaluation_point=1.0,
        order=5,
    ),
    "cosine": TaylorFamily(
        name="Trigonométrica (coseno)",
        formula="a·cos(b·x) + c",
        coefficients={"coefficient_a": 1.0, "coefficient_b": 1.0, "coefficient_c": 0.0},
        center=0.0,
        evaluation_point=1.0,
        order=4,
    ),
    "logarithmic": TaylorFamily(
        name="Logarítmica",
        formula="a·ln(x) + b",
        coefficients={"coefficient_a": 1.0, "coefficient_b": 0.0},
        center=1.0,
        evaluation_point=1.5,
        order=4,
        domain_start=0.0,
    ),
    "quadratic": TaylorFamily(
        name="Cuadrática",
        formula="a·x² + b·x + c",
        coefficients={"coefficient_a": 1.0, "coefficient_b": -2.0, "coefficient_c": -3.0},
        center=1.0,
        evaluation_point=2.5,
        order=2,
    ),
    "cubic": TaylorFamily(
        name="Cúbica",
        formula="a·x³ + b·x² + c·x + d",
        coefficients={
            "coefficient_a": 1.0,
            "coefficient_b": 0.0,
            "coefficient_c": -1.0,
            "coefficient_d": -2.0,
        },
        center=1.0,
        evaluation_point=1.8,
        order=3,
    ),
}


def _validate_coefficients(family: TaylorFamily, coefficients: dict[str, float]) -> tuple[float, ...]:
    if coefficients.keys() != family.coefficients.keys():
        expected = ", ".join(key.removeprefix("coefficient_") for key in family.coefficients)
        raise ValueError(f"La familia {family.name.lower()} requiere los coeficientes {expected}.")
    values = tuple(coefficients[key] for key in family.coefficients)
    try:
        valid = all(type(value) in (int, float) and math.isfinite(value) for value in values)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError("Los coeficientes deben ser números finitos.")
    return tuple(float(v) for v in values)


def evaluate_taylor_polynomial(x: float, center: float, coefficients: list[float]) -> float:
    """Evalúa T_n(x) con el esquema de Horner desplazado respecto al centro."""
    dx = x - center
    result = 0.0
    for coeff in reversed(coefficients):
        result = result * dx + coeff
    return _clean_zero(result)


def _build_evaluator_and_derivatives(
    family_id: str,
    values: tuple[float, ...],
    center: float,
    evaluation_point: float,
    order: int,
) -> tuple[Callable[[float], float], list[tuple[float, float]], float]:
    """Devuelve (f, [(derivada_k, coef_k), ...], cota_resto_lagrange)."""
    dx_abs = abs(evaluation_point - center)
    next_order = order + 1

    if family_id == "exponential":
        a, b, c = values

        def evaluate(t: float) -> float:
            return c if a == 0.0 else a * math.exp(b * t) + c

        try:
            exp_center = 0.0 if a == 0.0 else math.exp(b * center)
            exp_eval = 0.0 if a == 0.0 else math.exp(b * evaluation_point)
        except OverflowError as exc:
            raise ValueError("Desbordamiento numérico al evaluar la función exponencial.") from exc

        pairs: list[tuple[float, float]] = []
        for k in range(order + 1):
            if k == 0:
                val = _ensure_finite(c if a == 0.0 else a * exp_center + c, "término inicial")
                pairs.append((val, val))
            elif a == 0.0 or b == 0.0:
                pairs.append((0.0, 0.0))
            else:
                try:
                    deriv = _ensure_finite(a * (b ** k) * exp_center, f"la derivada de orden {k}")
                    coeff = _ensure_finite(
                        a * exp_center * ((b ** k) / math.factorial(k)),
                        f"el coeficiente de orden {k}",
                    )
                except OverflowError as exc:
                    raise ValueError(f"Desbordamiento numérico en la derivada de orden {k}.") from exc
                pairs.append((deriv, coeff))

        if a == 0.0 or b == 0.0 or dx_abs == 0.0:
            bound = 0.0
        else:
            try:
                max_exp = max(exp_center, exp_eval)
                ratio = 1.0
                factor = abs(b) * dx_abs
                for j in range(1, next_order + 1):
                    ratio *= factor / j
                bound = _ensure_finite(abs(a) * max_exp * ratio, "la cota del resto")
            except OverflowError as exc:
                raise ValueError("Desbordamiento numérico al calcular la cota del resto.") from exc
        return evaluate, pairs, bound

    if family_id in ("trigonometric", "cosine"):
        a, b, c = values
        is_sine = family_id == "trigonometric"

        def evaluate(t: float) -> float:
            if a == 0.0:
                return c
            return a * (math.sin(b * t) if is_sine else math.cos(b * t)) + c

        sin_0 = math.sin(b * center)
        cos_0 = math.cos(b * center)
        cycle_fn = _sin_cycle if is_sine else _cos_cycle

        pairs = []
        for k in range(order + 1):
            if k == 0:
                val = _ensure_finite(evaluate(center), "término inicial")
                pairs.append((val, val))
            elif a == 0.0 or b == 0.0:
                pairs.append((0.0, 0.0))
            else:
                trig = cycle_fn(k, sin_0, cos_0)
                if trig == 0.0:
                    pairs.append((0.0, 0.0))
                else:
                    try:
                        deriv = _ensure_finite(a * (b ** k) * trig, f"la derivada de orden {k}")
                        coeff = _ensure_finite(deriv / math.factorial(k), f"el coeficiente de orden {k}")
                    except OverflowError as exc:
                        raise ValueError(f"Desbordamiento numérico en la derivada de orden {k}.") from exc
                    pairs.append((deriv, coeff))

        if a == 0.0 or b == 0.0 or dx_abs == 0.0:
            bound = 0.0
        else:
            u_min, u_max = sorted((b * center, b * evaluation_point))
            # Para seno: derivada m par -> |sin|, m impar -> |cos|. Para coseno: al revés.
            uses_sin = (next_order % 2 == 0) if is_sine else (next_order % 2 == 1)
            max_trig = _max_abs_sin(u_min, u_max) if uses_sin else _max_abs_cos(u_min, u_max)
            try:
                ratio = 1.0
                factor = abs(b) * dx_abs
                for j in range(1, next_order + 1):
                    ratio *= factor / j
                bound = _ensure_finite(abs(a) * max_trig * ratio, "la cota del resto")
            except OverflowError as exc:
                raise ValueError("Desbordamiento numérico al calcular la cota del resto.") from exc
        return evaluate, pairs, bound

    if family_id == "logarithmic":
        a, b = values

        def evaluate(t: float) -> float:
            if t <= 0.0:
                raise ValueError("El logaritmo solo está definido para x > 0.")
            return a * math.log(t) + b

        pairs = []
        for k in range(order + 1):
            if k == 0:
                val = _ensure_finite(evaluate(center), "término inicial")
                pairs.append((val, val))
            elif a == 0.0:
                pairs.append((0.0, 0.0))
            else:
                sign = 1.0 if (k - 1) % 2 == 0 else -1.0
                try:
                    inv_pow = center ** (-k)
                    deriv = _ensure_finite(
                        a * sign * math.factorial(k - 1) * inv_pow,
                        f"la derivada de orden {k}",
                    )
                    coeff = _ensure_finite(a * sign * inv_pow / k, f"el coeficiente de orden {k}")
                except OverflowError as exc:
                    raise ValueError(f"Desbordamiento numérico en la derivada de orden {k}.") from exc
                pairs.append((deriv, coeff))

        if a == 0.0 or dx_abs == 0.0:
            bound = 0.0
        else:
            min_xi = min(center, evaluation_point)
            try:
                bound = _ensure_finite(
                    (abs(a) / next_order) * ((dx_abs / min_xi) ** next_order),
                    "la cota del resto",
                )
            except OverflowError as exc:
                raise ValueError("Desbordamiento numérico al calcular la cota del resto.") from exc
        return evaluate, pairs, bound

    if family_id == "quadratic":
        a, b, c = values

        def evaluate(t: float) -> float:
            return (a * t + b) * t + c

        pairs = []
        for k in range(order + 1):
            if k == 0:
                val = _ensure_finite(evaluate(center), "término inicial")
                pairs.append((val, val))
            elif k == 1:
                d1 = _ensure_finite(2.0 * a * center + b, "la primera derivada")
                pairs.append((d1, d1))
            elif k == 2:
                d2 = _ensure_finite(2.0 * a, "la segunda derivada")
                pairs.append((d2, _clean_zero(a)))
            else:
                pairs.append((0.0, 0.0))

        if dx_abs == 0.0 or order >= 2:
            bound = 0.0
        elif order == 0:
            max_d1 = max(abs(2.0 * a * center + b), abs(2.0 * a * evaluation_point + b))
            bound = _ensure_finite(max_d1 * dx_abs, "la cota del resto")
        else:
            bound = _ensure_finite(abs(a) * (dx_abs ** 2), "la cota del resto")
        return evaluate, pairs, bound

    if family_id == "cubic":
        a, b, c, d = values

        def evaluate(t: float) -> float:
            return ((a * t + b) * t + c) * t + d

        pairs = []
        for k in range(order + 1):
            if k == 0:
                val = _ensure_finite(evaluate(center), "término inicial")
                pairs.append((val, val))
            elif k == 1:
                d1 = _ensure_finite((3.0 * a * center + 2.0 * b) * center + c, "la primera derivada")
                pairs.append((d1, d1))
            elif k == 2:
                d2 = _ensure_finite(6.0 * a * center + 2.0 * b, "la segunda derivada")
                c2 = _ensure_finite(3.0 * a * center + b, "el coeficiente cuadrático")
                pairs.append((d2, c2))
            elif k == 3:
                d3 = _ensure_finite(6.0 * a, "la tercera derivada")
                pairs.append((d3, _clean_zero(a)))
            else:
                pairs.append((0.0, 0.0))

        if dx_abs == 0.0 or order >= 3:
            bound = 0.0
        elif order == 0:
            lo, hi = sorted((center, evaluation_point))
            candidates = [
                abs((3.0 * a * lo + 2.0 * b) * lo + c),
                abs((3.0 * a * hi + 2.0 * b) * hi + c),
            ]
            if a != 0.0:
                vertex = -b / (3.0 * a)
                if lo < vertex < hi:
                    candidates.append(abs((3.0 * a * vertex + 2.0 * b) * vertex + c))
            bound = _ensure_finite(max(candidates) * dx_abs, "la cota del resto")
        elif order == 1:
            max_d2 = max(abs(6.0 * a * center + 2.0 * b), abs(6.0 * a * evaluation_point + 2.0 * b))
            bound = _ensure_finite(0.5 * max_d2 * (dx_abs ** 2), "la cota del resto")
        else:
            bound = _ensure_finite(abs(a) * (dx_abs ** 3), "la cota del resto")
        return evaluate, pairs, bound

    raise ValueError("Selecciona una familia de funciones disponible.")


def _sample_taylor_plot(
    evaluate: Callable[[float], float],
    coefficients: list[float],
    center: float,
    evaluation_point: float,
    domain_start: float | None,
) -> TaylorPlotData:
    span = abs(evaluation_point - center)
    lo, hi = sorted((center, evaluation_point))
    if span == 0.0:
        margin = max(1.5, abs(center) * 0.5) if domain_start is None else max(0.8, center * 0.75)
    else:
        margin = max(span * 0.45, 0.5)

    start = lo - margin
    stop = hi + margin
    if domain_start is not None and start <= domain_start:
        distance = lo - domain_start
        start = domain_start + max(distance * 0.2, min(distance * 0.5, 1e-4))
    if not (math.isfinite(start) and math.isfinite(stop)) or start >= stop:
        start = lo - 1.0 if domain_start is None else (domain_start + lo) * 0.5
        stop = hi + 1.0

    x_values: list[float] = []
    for index in range(TAYLOR_SAMPLE_COUNT):
        fraction = index / (TAYLOR_SAMPLE_COUNT - 1)
        val = start * (1.0 - fraction) + stop * fraction
        x_values.append(_clean_zero(max(start, min(stop, val))))

    def safe_exact(t: float) -> float | None:
        if domain_start is not None and t <= domain_start:
            return None
        try:
            res = evaluate(t)
            return _clean_zero(res) if math.isfinite(res) else None
        except (ValueError, ArithmeticError):
            return None

    def safe_poly(t: float, poly_coeffs: list[float]) -> float | None:
        try:
            res = evaluate_taylor_polynomial(t, center, poly_coeffs)
            return res if math.isfinite(res) else None
        except (ValueError, ArithmeticError):
            return None

    exact_y = [safe_exact(t) for t in x_values]
    taylor_y = [safe_poly(t, coefficients) for t in x_values]

    # Seleccionar hasta dos órdenes intermedios con términos no nulos para visualizar convergencia.
    active_orders = [
        k for k in range(len(coefficients) - 1)
        if k == 0 or coefficients[k] != 0.0
    ]
    selected_orders: list[int] = []
    if len(active_orders) >= 2:
        # Preferir el primer orden lineal/no constante y el último previo a n.
        non_zero_higher = [k for k in active_orders if k > 0]
        if non_zero_higher:
            selected_orders.append(non_zero_higher[0])
            if len(non_zero_higher) >= 2 and non_zero_higher[-1] not in selected_orders:
                selected_orders.append(non_zero_higher[-1])
        else:
            selected_orders.append(0)
    elif len(active_orders) == 1 and len(coefficients) > 1:
        selected_orders.append(active_orders[0])

    intermediate_curves = [
        TaylorCurve(
            order=sub_order,
            y=[safe_poly(t, coefficients[: sub_order + 1]) for t in x_values],
        )
        for sub_order in selected_orders
    ]

    center_value = _ensure_finite(evaluate(center), "el valor en el centro")
    return TaylorPlotData(
        x=x_values,
        exact_y=exact_y,
        taylor_y=taylor_y,
        intermediate_curves=intermediate_curves,
        center_value=center_value,
    )


def calculate_taylor_series(
    family: str,
    coefficients: dict[str, float],
    center: float,
    evaluation_point: float,
    order: int,
) -> TaylorResult:
    """Calcula el polinomio de Taylor T_n(x), errores exactos/aproximados y cota de Lagrange."""
    try:
        family_def = TAYLOR_FAMILIES[family]
    except KeyError as exc:
        raise ValueError("Selecciona una familia de funciones disponible.") from exc

    values = _validate_coefficients(family_def, coefficients)

    if type(center) not in (int, float) or not math.isfinite(center):
        raise ValueError("El centro x₀ debe ser un número finito.")
    if type(evaluation_point) not in (int, float) or not math.isfinite(evaluation_point):
        raise ValueError("El punto de evaluación x debe ser un número finito.")
    if type(order) is not int or not 0 <= order <= MAX_TAYLOR_ORDER:
        raise ValueError(f"El orden del polinomio debe ser un entero entre 0 y {MAX_TAYLOR_ORDER}.")

    center = float(center)
    evaluation_point = float(evaluation_point)

    if family_def.domain_start is not None:
        if center <= family_def.domain_start:
            raise ValueError(
                f"El centro x₀ debe ser mayor que {family_def.domain_start:g} "
                f"para la función {family_def.name.lower()}."
            )
        if evaluation_point <= family_def.domain_start:
            raise ValueError(
                f"El punto de evaluación x debe ser mayor que {family_def.domain_start:g} "
                f"para la función {family_def.name.lower()}."
            )

    evaluate, pairs, truncation_bound = _build_evaluator_and_derivatives(
        family, values, center, evaluation_point, order
    )

    try:
        exact_value = _ensure_finite(evaluate(evaluation_point), "el valor verdadero f(x)")
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al evaluar la función en x.") from exc

    dx = evaluation_point - center
    poly_coefficients = [coeff for _, coeff in pairs]
    terms: list[TaylorTerm] = []
    partial_sum = 0.0
    dx_power = 1.0

    for k, (derivative, coeff) in enumerate(pairs):
        if k > 0:
            try:
                dx_power = _ensure_finite(dx_power * dx, f"(x - x₀)^{k}")
            except OverflowError as exc:
                raise ValueError("Desbordamiento numérico al evaluar las potencias del polinomio.") from exc
        term_value = _ensure_finite(coeff * dx_power, f"el término de orden {k}")
        previous_sum = partial_sum
        partial_sum = _ensure_finite(partial_sum + term_value, f"la suma parcial de orden {k}")
        abs_err = _ensure_finite(absolute_difference(exact_value, partial_sum), "el error absoluto")
        approx_err = None if k == 0 else _ensure_finite(absolute_difference(partial_sum, previous_sum), "el error aproximado")

        terms.append(
            TaylorTerm(
                order=k,
                derivative=derivative,
                coefficient=coeff,
                term_value=term_value,
                partial_sum=partial_sum,
                absolute_error=abs_err,
                approximate_error=approx_err,
            )
        )

    approximation = partial_sum
    absolute_error = terms[-1].absolute_error
    if exact_value == 0.0:
        relative_error = 0.0 if absolute_error == 0.0 else None
        relative_error_percent = 0.0 if absolute_error == 0.0 else None
    else:
        relative_error = _ensure_finite(absolute_error / abs(exact_value), "el error relativo")
        relative_error_percent = _ensure_finite(relative_error * 100.0, "el error relativo porcentual")

    plot = _sample_taylor_plot(
        evaluate=evaluate,
        coefficients=poly_coefficients,
        center=center,
        evaluation_point=evaluation_point,
        domain_start=family_def.domain_start,
    )

    return TaylorResult(
        family=family,
        center=_clean_zero(center),
        evaluation_point=_clean_zero(evaluation_point),
        order=order,
        exact_value=exact_value,
        approximation=approximation,
        absolute_error=absolute_error,
        relative_error=relative_error,
        relative_error_percent=relative_error_percent,
        truncation_error_bound=truncation_bound,
        coefficients=poly_coefficients,
        terms=terms,
        plot=plot,
    )
