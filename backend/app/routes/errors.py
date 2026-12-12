from fastapi import APIRouter, HTTPException

from app.methods.error_analysis import calculate_error
from app.schemas import ErrorRequest, ErrorResponse

router = APIRouter()


@router.post("/calculate", response_model=ErrorResponse)
def solve_error(parameters: ErrorRequest):
    try:
        return calculate_error(
            parameters.kind, parameters.first, parameters.second, parameters.bracket_confirmed
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
