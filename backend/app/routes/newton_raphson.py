from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from app.methods.functions import family_derivative, family_function
from app.methods.newton_raphson import newton_raphson
from app.schemas import NewtonRaphsonRequest, NewtonRaphsonResponse

router = APIRouter()


@router.post(
    "/newton-raphson",
    response_model=NewtonRaphsonResponse,
    summary="Calcular por Newton-Raphson",
)
def solve_newton_raphson(parameters: NewtonRaphsonRequest):
    try:
        function = family_function(parameters.family, parameters.coefficients)
        derivative = family_derivative(parameters.family, parameters.coefficients)
        result = newton_raphson(
            function, derivative, parameters.x0, parameters.tolerance, parameters.max_iterations
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return asdict(result)
