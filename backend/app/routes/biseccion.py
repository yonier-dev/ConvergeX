from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from app.methods.biseccion import bisection
from app.methods.functions import family_function
from app.schemas import BisectionInput, BisectionResponse, FamilyBisectionRequest
from app.utils.expressions import parse_expression

router = APIRouter()


@router.post("/bisection", response_model=BisectionResponse, summary="Calcular por bisección")
def solve_bisection(parameters: BisectionInput):
    try:
        if isinstance(parameters, FamilyBisectionRequest):
            function = family_function(parameters.family, parameters.coefficients)
            lower, upper = parameters.lower_bound, parameters.upper_bound
        else:
            function = parse_expression(parameters.expression)
            lower, upper = parameters.a, parameters.b
        result = bisection(
            function, lower, upper, parameters.tolerance, parameters.max_iterations
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return asdict(result)
