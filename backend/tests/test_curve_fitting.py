import asyncio
import math

import httpx
import pytest

from app.main import app
from app.methods.curve_fitting import fit_curve


def api_request(method: str, path: str, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_regresion_lineal_exacta_y_prediccion():
    points = [(0.0, -2.0), (1.0, 1.0), (2.0, 4.0), (4.0, 10.0)]
    result = fit_curve(points, model="linear", evaluation_point=5.0)

    assert result.parameter_a == pytest.approx(3.0)
    assert result.parameter_b == pytest.approx(-2.0)
    assert result.r_squared == pytest.approx(1.0)
    assert result.linearized_r_squared == pytest.approx(1.0)
    assert result.correlation == pytest.approx(1.0)
    assert result.sse == pytest.approx(0.0, abs=1e-14)
    assert result.standard_error == pytest.approx(0.0, abs=1e-14)
    assert result.evaluation_result == pytest.approx(13.0)
    assert result.sums.sum_x == pytest.approx(7.0)
    assert result.sums.sum_y == pytest.approx(13.0)


def test_estabilidad_numerica_con_abscisas_desplazadas_y_recta_horizontal():
    # Con x ~ 1e8 la fórmula ingenua n·Σx² - (Σx)² pierde dígitos significativos en float64.
    base = 1e8
    points = [(base + 1.0, 3.0), (base + 2.0, 5.0), (base + 3.0, 7.0)]
    result = fit_curve(points, model="linear")
    assert result.parameter_a == pytest.approx(2.0)
    assert result.r_squared == pytest.approx(1.0)

    horizontal = fit_curve([(1.0, 4.5), (2.0, 4.5), (5.0, 4.5)], model="linear")
    assert horizontal.parameter_a == 0.0
    assert horizontal.parameter_b == pytest.approx(4.5)
    assert horizontal.r_squared == 1.0


def test_modelo_exponencial_linealizado_creciente_y_decreciente():
    a_true, b_true = 2.5, -0.4
    points = [(x, a_true * math.exp(b_true * x)) for x in (0.0, 1.0, 2.0, 3.0, 5.0)]
    result = fit_curve(points, model="exponential", evaluation_point=2.5)

    assert result.parameter_a == pytest.approx(a_true)
    assert result.parameter_b == pytest.approx(b_true)
    assert result.linearized_intercept == pytest.approx(math.log(a_true))
    assert result.r_squared == pytest.approx(1.0)
    assert result.linearized_r_squared == pytest.approx(1.0)
    assert result.correlation == pytest.approx(-1.0)
    assert result.evaluation_result == pytest.approx(a_true * math.exp(b_true * 2.5))
    assert all(pt.transformed_y == pytest.approx(math.log(pt.y)) for pt in result.points)


def test_errores_de_validacion_en_ajuste_de_curvas():
    with pytest.raises(ValueError, match="entre 2 y"):
        fit_curve([(1.0, 2.0)], model="linear")

    with pytest.raises(ValueError, match="coordenadas x distintas"):
        fit_curve([(3.0, 1.0), (3.0, 5.0), (3.0, 9.0)], model="linear")

    with pytest.raises(ValueError, match="mayores que cero"):
        fit_curve([(0.0, 2.0), (1.0, 0.0), (2.0, 4.0)], model="exponential")

    with pytest.raises(ValueError, match="mayores que cero"):
        fit_curve([(0.0, 2.0), (1.0, -1.5), (2.0, 4.0)], model="exponential")


def test_endpoint_api_de_ajuste_de_curvas():
    payload = {
        "model": "exponential",
        "points": [
            {"x": 0, "y": 1.5},
            {"x": 1, "y": 2.5},
            {"x": 2, "y": 4.1},
            {"x": 3, "y": 6.7},
            {"x": 4, "y": 11.1},
        ],
        "evaluation_point": 2.5,
    }
    response = api_request("POST", "/api/methods/curve-fitting", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["model"] == "exponential"
    assert body["parameter_a"] > 0
    assert body["parameter_b"] > 0
    assert 0.99 < body["linearized_r_squared"] <= 1.0
    assert len(body["points"]) == 5
    assert len(body["plot"]["x"]) == len(body["plot"]["y"]) == 301

    too_few = api_request(
        "POST",
        "/api/methods/curve-fitting",
        json={"model": "linear", "points": [{"x": 1, "y": 2}]},
    )
    assert too_few.status_code == 422
    assert too_few.json()["detail"][0]["msg"] == "Ingresa al menos dos puntos."

    non_positive = api_request(
        "POST",
        "/api/methods/curve-fitting",
        json={"model": "exponential", "points": [{"x": 0, "y": 1}, {"x": 1, "y": -2}]},
    )
    assert non_positive.status_code == 422
    assert "mayores que cero" in non_positive.json()["detail"]
