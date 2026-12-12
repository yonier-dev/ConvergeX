from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from app.methods.curve_fitting import fit_curve
from app.schemas import CurveFittingRequest, CurveFittingResponse

router = APIRouter()


@router.post(
    "/curve-fitting",
    response_model=CurveFittingResponse,
    summary="Ajustar curva lineal o exponencial por mínimos cuadrados",
)
def solve_curve_fitting(parameters: CurveFittingRequest):
    try:
        points = [(point.x, point.y) for point in parameters.points]
        result = fit_curve(
            points=points,
            model=parameters.model,
            evaluation_point=parameters.evaluation_point,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return asdict(result)
