from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from app.methods.functions import family_function
from app.methods.secante import secant
from app.schemas import SecantRequest, SecantResponse

router = APIRouter()


@router.post("/secant", response_model=SecantResponse, summary="Calcular por el método de la secante")
def solve_secant(parameters: SecantRequest):
    try:
        function = family_function(parameters.family, parameters.coefficients)
        result = secant(
            function,
            parameters.x0,
            parameters.x1,
            parameters.tolerance,
            parameters.max_iterations,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return asdict(result)
