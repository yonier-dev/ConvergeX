from fastapi import APIRouter, HTTPException

from app.methods.divided_differences import (
    calculate_divided_differences,
    evaluate_newton,
)

from app.schemas import (
    DividedDifferencesRequest,
    DividedDifferencesResponse,
)

router = APIRouter()


@router.post(
    "/divided-differences",
    response_model=DividedDifferencesResponse,
    summary="Calcular interpolación de Newton mediante diferencias divididas",
)
def solve_divided_differences(
    parameters: DividedDifferencesRequest,
):
    try:
        # Convertir los puntos recibidos al formato del algoritmo
        points = [
            (point.x, point.y)
            for point in parameters.points
        ]

        # Calcular la tabla de diferencias divididas
        result = calculate_divided_differences(points)

        # Evaluar el polinomio si se proporcionó un valor
        evaluation_result = None

        if parameters.evaluation_point is not None:
            evaluation_result = evaluate_newton(
                parameters.evaluation_point,
                result.x_values,
                result.coefficients,
            )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return DividedDifferencesResponse(
        x_values=result.x_values,
        table=result.table,
        coefficients=result.coefficients,
        evaluation_point=parameters.evaluation_point,
        evaluation_result=evaluation_result,
    )
