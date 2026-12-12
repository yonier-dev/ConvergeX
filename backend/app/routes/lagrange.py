from fastapi import APIRouter, HTTPException

from app.methods.lagrange import calculate_lagrange
from app.schemas import (
    DividedDifferencesRequest,
    LagrangeResponse,
)

router = APIRouter()


@router.post(
    "/lagrange",
    response_model=LagrangeResponse,
    summary="Calcular interpolación mediante el método de Lagrange",
)
def solve_lagrange(parameters: DividedDifferencesRequest):
    try:
        points = [
            (point.x, point.y)
            for point in parameters.points
        ]

        result = calculate_lagrange(
            points,
            parameters.evaluation_point,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return LagrangeResponse(
        x_values=result.x_values,
        y_values=result.y_values,
        basis_polynomials=result.basis_polynomials,
        coefficients=result.coefficients,
        evaluation_point=result.evaluation_point,
        evaluation_result=result.evaluation_result,
    )
