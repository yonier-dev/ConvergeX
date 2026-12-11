from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from app.methods.taylor import TAYLOR_FAMILIES, calculate_taylor_series
from app.schemas import TaylorFamilyResponse, TaylorRequest, TaylorResponse

router = APIRouter()


@router.get(
    "/taylor/functions",
    response_model=list[TaylorFamilyResponse],
    summary="Consultar las familias disponibles para Series de Taylor",
)
def list_taylor_families():
    return [
        TaylorFamilyResponse(
            id=identifier,
            name=family.name,
            formula=family.formula,
            coefficients=family.coefficients,
            center=family.center,
            evaluation_point=family.evaluation_point,
            order=family.order,
            domain_start=family.domain_start,
        )
        for identifier, family in TAYLOR_FAMILIES.items()
    ]


@router.post(
    "/taylor",
    response_model=TaylorResponse,
    summary="Calcular aproximación por serie de Taylor y cotas de error",
)
def solve_taylor(parameters: TaylorRequest):
    try:
        result = calculate_taylor_series(
            family=parameters.family,
            coefficients=parameters.coefficients,
            center=parameters.center,
            evaluation_point=parameters.evaluation_point,
            order=parameters.order,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return asdict(result)
