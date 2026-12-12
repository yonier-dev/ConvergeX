from fastapi import APIRouter, HTTPException

from app.methods.functions import FAMILIES, family_function, sample_function
from app.schemas import FamilyResponse, SampleRequest, SampleResponse

router = APIRouter()


@router.get("", response_model=list[FamilyResponse], summary="Consultar las familias de funciones")
def list_families():
    return [
        FamilyResponse(
            id=identifier,
            name=family.name,
            formula=family.formula,
            coefficients=family.coefficients,
            lower_bound=family.interval[0],
            upper_bound=family.interval[1],
            domain_start=family.domain_start,
            derivative_formula=family.derivative_formula,
        )
        for identifier, family in FAMILIES.items()
    ]


@router.post("/sample", response_model=SampleResponse, summary="Muestrear una función real")
def sample(parameters: SampleRequest):
    try:
        function = family_function(parameters.family, parameters.coefficients)
        x, y, endpoint_values = sample_function(
            function, parameters.lower_bound, parameters.upper_bound
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return SampleResponse(x=x, y=y, endpoint_values=endpoint_values)
