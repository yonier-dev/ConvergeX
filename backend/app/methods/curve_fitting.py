"""Ajuste de curvas por mínimos cuadrados: regresión lineal y modelo exponencial linealizado."""

import math
from dataclasses import dataclass
from typing import Literal

MAX_FITTING_POINTS = 100
CURVE_SAMPLE_COUNT = 301

CurveModel = Literal["linear", "exponential"]


def _clean_zero(value: float) -> float:
    return 0.0 if value == 0.0 else float(value)


def _ensure_finite(value: float, label: str = "resultado") -> float:
    if not math.isfinite(value):
        raise ValueError(f"Desbordamiento numérico al calcular {label}.")
    return _clean_zero(value)


@dataclass
class LeastSquaresSums:
    count: int
    sum_x: float
    sum_y: float
    sum_xx: float
    sum_xy: float
    mean_x: float
    mean_y: float
    sum_ln_y: float | None = None
    sum_x_ln_y: float | None = None
    mean_ln_y: float | None = None


@dataclass
class FittedPoint:
    index: int
    x: float
    y: float
    transformed_y: float | None
    predicted_y: float
    residual: float
    squared_error: float


@dataclass
class CurveFitPlotData:
    x: list[float]
    y: list[float | None]


@dataclass
class CurveFittingResult:
    model: CurveModel
    parameter_a: float
    parameter_b: float
    linearized_intercept: float | None
    r_squared: float
    linearized_r_squared: float
    correlation: float
    sse: float
    sst: float
    rmse: float
    standard_error: float
    evaluation_point: float | None
    evaluation_result: float | None
    sums: LeastSquaresSums
    points: list[FittedPoint]
    plot: CurveFitPlotData


def evaluate_fitted_curve(model: CurveModel, parameter_a: float, parameter_b: float, x: float) -> float:
    """Evalúa el modelo ajustado en un punto real finito."""
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError("El valor de x debe ser un número finito.")
    x_val = float(x)
    try:
        if model == "linear":
            value = parameter_a * x_val + parameter_b
        elif model == "exponential":
            value = 0.0 if parameter_a == 0.0 else parameter_a * math.exp(parameter_b * x_val)
        else:
            raise ValueError("Selecciona un modelo de ajuste válido.")
    except OverflowError as exc:
        raise ValueError(f"Desbordamiento numérico al evaluar el modelo en x = {x_val:g}.") from exc
    return _ensure_finite(value, f"la evaluación en x = {x_val:g}")


def fit_curve(
    points: list[tuple[float, float]],
    model: CurveModel = "linear",
    evaluation_point: float | None = None,
) -> CurveFittingResult:
    """Ajusta una recta (y = a·x + b) o una curva exponencial (y = a·e^(b·x)) por mínimos cuadrados."""
    if model not in ("linear", "exponential"):
        raise ValueError("Selecciona un modelo válido: lineal o exponencial.")

    n = len(points)
    if not 2 <= n <= MAX_FITTING_POINTS:
        raise ValueError(f"Ingresa entre 2 y {MAX_FITTING_POINTS} puntos para realizar el ajuste.")

    x_values: list[float] = []
    y_values: list[float] = []
    for raw_x, raw_y in points:
        if (
            type(raw_x) not in (int, float)
            or type(raw_y) not in (int, float)
            or not (math.isfinite(raw_x) and math.isfinite(raw_y))
        ):
            raise ValueError("Todas las coordenadas (x, y) deben ser números finitos.")
        x_values.append(float(raw_x))
        y_values.append(float(raw_y))

    if evaluation_point is not None:
        if type(evaluation_point) not in (int, float) or not math.isfinite(evaluation_point):
            raise ValueError("El punto de evaluación debe ser un número finito.")
        evaluation_point = float(evaluation_point)

    if model == "exponential" and any(y <= 0.0 for y in y_values):
        raise ValueError(
            "El modelo exponencial linealizado requiere que todos los valores de y sean mayores que cero."
        )

    sum_x = _ensure_finite(math.fsum(x_values), "la sumatoria de x")
    sum_y = _ensure_finite(math.fsum(y_values), "la sumatoria de y")
    try:
        sum_xx = _ensure_finite(math.fsum(x * x for x in x_values), "la sumatoria de x²")
        sum_xy = _ensure_finite(math.fsum(x * y for x, y in zip(x_values, y_values)), "la sumatoria de x·y")
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al calcular las sumatorias de mínimos cuadrados.") from exc

    mean_x = sum_x / n
    mean_y = sum_y / n
    try:
        s_xx = _ensure_finite(math.fsum((x - mean_x) ** 2 for x in x_values), "la varianza de x")
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al calcular la dispersión en x.") from exc

    if s_xx == 0.0:
        raise ValueError("Los puntos deben tener al menos dos coordenadas x distintas.")

    if model == "linear":
        target_y = y_values
        mean_target = mean_y
        sum_ln_y = None
        sum_x_ln_y = None
        mean_ln_y = None
    else:
        target_y = [math.log(y) for y in y_values]
        sum_ln_y = _ensure_finite(math.fsum(target_y), "la sumatoria de ln(y)")
        try:
            sum_x_ln_y = _ensure_finite(
                math.fsum(x * ly for x, ly in zip(x_values, target_y)),
                "la sumatoria de x·ln(y)",
            )
        except OverflowError as exc:
            raise ValueError("Desbordamiento numérico al calcular las sumatorias linealizadas.") from exc
        mean_ln_y = sum_ln_y / n
        mean_target = mean_ln_y

    try:
        s_xy = _ensure_finite(
            math.fsum((x - mean_x) * (ty - mean_target) for x, ty in zip(x_values, target_y)),
            "la covarianza",
        )
        s_tt_lin = _ensure_finite(
            math.fsum((ty - mean_target) ** 2 for ty in target_y),
            "la variación total linealizada",
        )
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al resolver las ecuaciones normales.") from exc

    slope = _ensure_finite(s_xy / s_xx, "la pendiente")
    intercept = _ensure_finite(mean_target - slope * mean_x, "la ordenada al origen")

    # Coeficiente de determinación en el sistema linealizado (OLS).
    try:
        sse_lin = _ensure_finite(
            math.fsum((ty - (slope * x + intercept)) ** 2 for x, ty in zip(x_values, target_y)),
            "el error cuadrático linealizado",
        )
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al calcular los residuos linealizados.") from exc

    if s_tt_lin == 0.0:
        linearized_r_squared = 1.0
    else:
        linearized_r_squared = _clean_zero(max(0.0, min(1.0, 1.0 - sse_lin / s_tt_lin)))

    if slope == 0.0:
        correlation = 1.0 if s_tt_lin == 0.0 else 0.0
    else:
        correlation = _clean_zero(math.copysign(math.sqrt(linearized_r_squared), slope))

    if model == "linear":
        parameter_a = slope
        parameter_b = intercept
        linearized_intercept = None
    else:
        try:
            parameter_a = _ensure_finite(math.exp(intercept), "el coeficiente a = e^A")
        except OverflowError as exc:
            raise ValueError("Desbordamiento numérico al recuperar el parámetro exponencial a.") from exc
        if parameter_a <= 0.0:
            raise ValueError("El parámetro exponencial a resultó fuera de rango numérico.")
        parameter_b = slope
        linearized_intercept = intercept

    fitted_points: list[FittedPoint] = []
    squared_errors: list[float] = []
    for idx, (x_val, y_val) in enumerate(zip(x_values, y_values), start=1):
        predicted = evaluate_fitted_curve(model, parameter_a, parameter_b, x_val)
        residual = _ensure_finite(y_val - predicted, f"el residuo del punto {idx}")
        try:
            sq_error = _ensure_finite(residual * residual, f"el error cuadrático del punto {idx}")
        except OverflowError as exc:
            raise ValueError("Desbordamiento numérico al elevar al cuadrado los residuos.") from exc
        squared_errors.append(sq_error)
        fitted_points.append(
            FittedPoint(
                index=idx,
                x=_clean_zero(x_val),
                y=_clean_zero(y_val),
                transformed_y=_clean_zero(target_y[idx - 1]) if model == "exponential" else None,
                predicted_y=predicted,
                residual=residual,
                squared_error=sq_error,
            )
        )

    try:
        sse = _ensure_finite(math.fsum(squared_errors), "la suma de cuadrados de los residuos")
        sst = _ensure_finite(math.fsum((y - mean_y) ** 2 for y in y_values), "la suma total de cuadrados")
    except OverflowError as exc:
        raise ValueError("Desbordamiento numérico al calcular las métricas globales de error.") from exc

    if model == "linear":
        r_squared = linearized_r_squared
    elif sst == 0.0:
        r_squared = 1.0 if sse == 0.0 else 0.0
    else:
        r_squared = _clean_zero(min(1.0, 1.0 - sse / sst))

    rmse = _ensure_finite(math.sqrt(sse / n), "el error cuadrático medio (RMSE)")
    standard_error = 0.0 if n <= 2 else _ensure_finite(math.sqrt(sse / (n - 2)), "el error estándar")

    evaluation_result = (
        evaluate_fitted_curve(model, parameter_a, parameter_b, evaluation_point)
        if evaluation_point is not None
        else None
    )

    # Muestrear la curva ajustada para la gráfica con un margen visual del 15 %.
    all_x = list(x_values)
    if evaluation_point is not None:
        all_x.append(evaluation_point)
    min_x = min(all_x)
    max_x = max(all_x)
    span = max_x - min_x
    padding = span * 0.15 if span > 0.0 else 1.0
    lower = min_x - padding if math.isfinite(min_x - padding) else min_x
    upper = max_x + padding if math.isfinite(max_x + padding) else max_x

    plot_x: list[float] = []
    plot_y: list[float | None] = []
    for i in range(CURVE_SAMPLE_COUNT):
        fraction = i / (CURVE_SAMPLE_COUNT - 1)
        px = _clean_zero(max(lower, min(upper, lower * (1.0 - fraction) + upper * fraction)))
        plot_x.append(px)
        try:
            plot_y.append(evaluate_fitted_curve(model, parameter_a, parameter_b, px))
        except ValueError:
            plot_y.append(None)

    sums = LeastSquaresSums(
        count=n,
        sum_x=sum_x,
        sum_y=sum_y,
        sum_xx=sum_xx,
        sum_xy=sum_xy,
        mean_x=_clean_zero(mean_x),
        mean_y=_clean_zero(mean_y),
        sum_ln_y=sum_ln_y,
        sum_x_ln_y=sum_x_ln_y,
        mean_ln_y=_clean_zero(mean_ln_y) if mean_ln_y is not None else None,
    )

    return CurveFittingResult(
        model=model,
        parameter_a=parameter_a,
        parameter_b=parameter_b,
        linearized_intercept=linearized_intercept,
        r_squared=r_squared,
        linearized_r_squared=linearized_r_squared,
        correlation=correlation,
        sse=sse,
        sst=sst,
        rmse=rmse,
        standard_error=standard_error,
        evaluation_point=_clean_zero(evaluation_point) if evaluation_point is not None else None,
        evaluation_result=evaluation_result,
        sums=sums,
        points=fitted_points,
        plot=CurveFitPlotData(x=plot_x, y=plot_y),
    )
