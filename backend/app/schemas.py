from typing import Annotated

from pydantic import BaseModel, ConfigDict, Discriminator, Field, FiniteFloat, Tag

from app.methods.error_analysis import ErrorKind
from app.methods.biseccion import MAX_ITERATIONS, StopReason
from app.methods.curve_fitting import MAX_FITTING_POINTS, CurveModel
from app.methods.newton_raphson import NewtonStopReason
from app.methods.secante import SecantStopReason
from app.methods.taylor import MAX_TAYLOR_ORDER
from app.utils.expressions import MAX_EXPRESSION_LENGTH


class BisectionRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    expression: str = Field(min_length=1, max_length=MAX_EXPRESSION_LENGTH)
    a: FiniteFloat
    b: FiniteFloat
    tolerance: FiniteFloat = Field(gt=0)
    max_iterations: int = Field(ge=1, le=MAX_ITERATIONS)


class SampleRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    family: str = Field(min_length=1, max_length=24)
    coefficients: dict[str, FiniteFloat] = Field(min_length=2, max_length=4)
    lower_bound: FiniteFloat
    upper_bound: FiniteFloat


class FamilyBisectionRequest(SampleRequest):
    tolerance: FiniteFloat = Field(gt=0)
    max_iterations: int = Field(ge=1, le=MAX_ITERATIONS)


def _request_format(data):
    if isinstance(data, dict):
        return "family" if "family" in data or "coefficients" in data else "expression"
    return "family" if isinstance(data, FamilyBisectionRequest) else "expression"


BisectionInput = Annotated[
    Annotated[FamilyBisectionRequest, Tag("family")]
    | Annotated[BisectionRequest, Tag("expression")],
    Discriminator(_request_format),
]


class FamilyResponse(BaseModel):
    id: str
    name: str
    formula: str
    coefficients: dict[str, float]
    lower_bound: float
    upper_bound: float
    domain_start: float | None
    derivative_formula: str


class SampleResponse(BaseModel):
    x: list[float]
    y: list[float | None]
    endpoint_values: list[float | None]


class IterationResponse(BaseModel):
    iteration: int
    a: float
    b: float
    midpoint: float
    function_value: float
    estimated_error: float


class BisectionResponse(BaseModel):
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: StopReason
    history: list[IterationResponse]


class OpenMethodRequest(BaseModel):
    """Campos comunes de los métodos abiertos (Newton-Raphson y secante)."""

    model_config = ConfigDict(strict=True, extra="forbid")

    family: str = Field(min_length=1, max_length=24)
    coefficients: dict[str, FiniteFloat] = Field(min_length=2, max_length=4)
    tolerance: FiniteFloat = Field(gt=0)
    max_iterations: int = Field(ge=1, le=MAX_ITERATIONS)


class NewtonRaphsonRequest(OpenMethodRequest):
    x0: FiniteFloat


class SecantRequest(OpenMethodRequest):
    x0: FiniteFloat
    x1: FiniteFloat


class NewtonIterationResponse(BaseModel):
    iteration: int
    x: float
    function_value: float
    derivative_value: float
    next_x: float
    next_function_value: float
    estimated_error: float


class NewtonRaphsonResponse(BaseModel):
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: NewtonStopReason
    history: list[NewtonIterationResponse]


class SecantIterationResponse(BaseModel):
    iteration: int
    previous_x: float
    x: float
    previous_function_value: float
    function_value: float
    next_x: float
    next_function_value: float
    estimated_error: float


class SecantResponse(BaseModel):
    root: float
    function_value: float
    iterations: int
    estimated_error: float
    converged: bool
    reason: SecantStopReason
    history: list[SecantIterationResponse]


class InterpolationPoint(BaseModel):#Punto x ,y Ingresado por el usuario
    model_config = ConfigDict(strict=True, extra="forbid")

    x: FiniteFloat
    y: FiniteFloat


class DividedDifferencesRequest(BaseModel):#Datos que recibe el backend
    model_config = ConfigDict(strict=True, extra="forbid")
        #Contiene una lista de puntos y un valor opcional donde evaluar polinomio
    points: list[InterpolationPoint] = Field(min_length=2, max_length=100)
    evaluation_point: FiniteFloat | None = None


class DividedDifferencesResponse(BaseModel):#Representa resultados que devuelve el backend
    x_values: list[float]  
    table: list[list[float | None]]
    coefficients: list[float]
    evaluation_point: float | None
    evaluation_result: float | None


class TaylorFamilyResponse(BaseModel):
    id: str
    name: str
    formula: str
    coefficients: dict[str, float]
    center: float
    evaluation_point: float
    order: int
    domain_start: float | None


class TaylorRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    family: str = Field(min_length=1, max_length=24)
    coefficients: dict[str, FiniteFloat] = Field(min_length=2, max_length=4)
    center: FiniteFloat
    evaluation_point: FiniteFloat
    order: int = Field(ge=0, le=MAX_TAYLOR_ORDER)


class TaylorTermResponse(BaseModel):
    order: int
    derivative: float
    coefficient: float
    term_value: float
    partial_sum: float
    absolute_error: float
    approximate_error: float | None


class TaylorCurveResponse(BaseModel):
    order: int
    y: list[float | None]


class TaylorPlotResponse(BaseModel):
    x: list[float]
    exact_y: list[float | None]
    taylor_y: list[float | None]
    intermediate_curves: list[TaylorCurveResponse]
    center_value: float


class TaylorResponse(BaseModel):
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
    terms: list[TaylorTermResponse]
    plot: TaylorPlotResponse


class CurveFittingRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    model: CurveModel
    points: list[InterpolationPoint] = Field(min_length=2, max_length=MAX_FITTING_POINTS)
    evaluation_point: FiniteFloat | None = None


class LeastSquaresSumsResponse(BaseModel):
    count: int
    sum_x: float
    sum_y: float
    sum_xx: float
    sum_xy: float
    mean_x: float
    mean_y: float
    sum_ln_y: float | None
    sum_x_ln_y: float | None
    mean_ln_y: float | None


class FittedPointResponse(BaseModel):
    index: int
    x: float
    y: float
    transformed_y: float | None
    predicted_y: float
    residual: float
    squared_error: float


class CurveFitPlotResponse(BaseModel):
    x: list[float]
    y: list[float | None]


class CurveFittingResponse(BaseModel):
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
    sums: LeastSquaresSumsResponse
    points: list[FittedPointResponse]
    plot: CurveFitPlotResponse


class LagrangeResponse(BaseModel):
    x_values: list[float]
    y_values: list[float]
    basis_polynomials: list[list[float]]
    coefficients: list[float]
    evaluation_point: float | None
    evaluation_result: float | None


class ErrorRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    kind: ErrorKind
    first: FiniteFloat
    second: FiniteFloat
    bracket_confirmed: bool = False


class ErrorResponse(BaseModel):
    formula: str
    substitution: str
    result: FiniteFloat
