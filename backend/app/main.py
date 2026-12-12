import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

#fastapi dev app/main.py para montar servidor
#http://127.0.0.1:5173/#main

from app.routes.biseccion import router as bisection_router
from app.routes.curve_fitting import router as curve_fitting_router
from app.routes.errors import router as errors_router
from app.routes.functions import router as functions_router
from app.routes.interpolation import router as interpolation_router  # Ruta para el metodo interpolation
from app.routes.lagrange import router as lagrange_router
from app.routes.newton_raphson import router as newton_raphson_router
from app.routes.secante import router as secant_router
from app.routes.taylor import router as taylor_router

app = FastAPI(title="ConvergeX", version="0.4.0")
app.include_router(errors_router, prefix="/api/errors", tags=["Teoría del error"])
app.include_router(bisection_router, prefix="/api/methods", tags=["Búsqueda de raíces"])
app.include_router(newton_raphson_router, prefix="/api/methods", tags=["Búsqueda de raíces"])
app.include_router(secant_router, prefix="/api/methods", tags=["Búsqueda de raíces"])
app.include_router(taylor_router, prefix="/api/methods", tags=["Series de Taylor"])
app.include_router(curve_fitting_router, prefix="/api/methods", tags=["Ajuste de curvas"])
app.include_router(functions_router, prefix="/api/functions", tags=["Familias de funciones"])
app.include_router(
    interpolation_router,
    prefix="/api/interpolation",
    tags=["Interpolación"],
)

app.include_router(lagrange_router, prefix="/api/interpolation", tags=["Interpolación"])

_VALIDATION_MESSAGES = {
    "missing": "Campo obligatorio.",
    "float_type": "Ingresa un número.",
    "finite_number": "Ingresa un número finito.",
    "int_type": "Ingresa un número entero.",
    "string_type": "Ingresa texto.",
    "string_too_short": "Ingresa texto.",
    "string_too_long": "El texto supera la longitud permitida.",
    "dict_type": "Envía los coeficientes en un objeto JSON.",
    "list_type": "Envía una lista de puntos.",
    "literal_error": "Selecciona una opción válida.",
    "too_short": "Faltan coeficientes.",
    "too_long": "Se recibieron demasiados coeficientes.",
    "greater_than": "El valor debe ser mayor que el mínimo permitido.",
    "greater_than_equal": "El valor es menor que el mínimo permitido.",
    "less_than_equal": "El valor supera el máximo permitido.",
    "extra_forbidden": "Campo no admitido.",
    "json_invalid": "El cuerpo de la solicitud debe ser JSON válido.",
    "model_attributes_type": "Envía los parámetros en un objeto JSON.",
}


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    detail = []
    for error in exc.errors():
        location = error["loc"]
        if request.url.path == "/api/methods/bisection" and location[:2] in (
            ("body", "expression"), ("body", "family"),
        ):
            location = location[:1] + location[2:]
        message = _VALIDATION_MESSAGES.get(error["type"], "Valor inválido.")
        if "points" in location:
            if error["type"] == "too_short":
                message = "Ingresa al menos dos puntos."
            elif error["type"] == "too_long":
                message = "Se superó el máximo de puntos permitidos."
        detail.append({
            "loc": location,
            "type": error["type"],
            "msg": message,
        })
    return JSONResponse(status_code=422, content={"detail": detail})


@app.get("/api/health", tags=["Sistema"], summary="Comprobar el estado de la API")
def health() -> dict[str, str]:
    return {"status": "ok"}


static_dir = os.environ.get("CONVERGEX_STATIC_DIR")
if static_dir:
    frontend = Path(static_dir)
    if not (frontend / "index.html").is_file():
        raise RuntimeError(f"No se encontró el frontend compilado en {frontend}.")
    # Registrar el montaje al final mantiene la prioridad de la API y Swagger.
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
