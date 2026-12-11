import asyncio
import math

import httpx
import pytest

from app.main import app
from app.methods.taylor import TAYLOR_FAMILIES, calculate_taylor_series


def api_request(method: str, path: str, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_maclaurin_exponencial_y_cota_de_lagrange():
    coeffs = {"coefficient_a": 1.0, "coefficient_b": 1.0, "coefficient_c": 0.0}
    result = calculate_taylor_series("exponential", coeffs, center=0.0, evaluation_point=1.0, order=4)

    assert result.exact_value == pytest.approx(math.e)
    assert result.approximation == pytest.approx(65 / 24)
    assert result.absolute_error == pytest.approx(math.e - 65 / 24)
    assert result.truncation_error_bound == pytest.approx(math.e / 120)
    assert result.absolute_error <= result.truncation_error_bound
    assert result.relative_error == pytest.approx(result.absolute_error / math.e)
    assert result.relative_error_percent == pytest.approx(result.relative_error * 100)
    assert len(result.terms) == 5
    assert result.terms[0].approximate_error is None
    for k in range(1, 5):
        assert result.terms[k].approximate_error == pytest.approx(abs(result.terms[k].term_value))


def test_seno_y_coseno_anulan_terminos_exactamente_en_cero():
    coeffs = {"coefficient_a": 1.0, "coefficient_b": 1.0, "coefficient_c": 0.0}
    sine = calculate_taylor_series("trigonometric", coeffs, center=0.0, evaluation_point=0.8, order=5)
    cosine = calculate_taylor_series("cosine", coeffs, center=0.0, evaluation_point=0.8, order=4)

    assert sine.coefficients[0] == 0.0
    assert sine.coefficients[2] == 0.0
    assert sine.coefficients[4] == 0.0
    assert sine.coefficients[1] == pytest.approx(1.0)
    assert sine.coefficients[3] == pytest.approx(-1 / 6)
    assert sine.coefficients[5] == pytest.approx(1 / 120)
    assert sine.absolute_error <= sine.truncation_error_bound + 1e-15

    assert cosine.coefficients[1] == 0.0
    assert cosine.coefficients[3] == 0.0
    assert cosine.coefficients[0] == pytest.approx(1.0)
    assert cosine.coefficients[2] == pytest.approx(-0.5)
    assert cosine.coefficients[4] == pytest.approx(1 / 24)
    assert cosine.absolute_error <= cosine.truncation_error_bound + 1e-15


def test_logaritmo_centrado_en_uno_y_validacion_de_dominio():
    coeffs = {"coefficient_a": 1.0, "coefficient_b": 0.0}
    result = calculate_taylor_series("logarithmic", coeffs, center=1.0, evaluation_point=1.5, order=4)

    assert result.coefficients == pytest.approx([0.0, 1.0, -0.5, 1 / 3, -0.25])
    assert result.exact_value == pytest.approx(math.log(1.5))
    assert result.absolute_error <= result.truncation_error_bound + 1e-15

    with pytest.raises(ValueError, match="centro"):
        calculate_taylor_series("logarithmic", coeffs, center=0.0, evaluation_point=1.5, order=3)
    with pytest.raises(ValueError, match="punto de evaluación"):
        calculate_taylor_series("logarithmic", coeffs, center=1.0, evaluation_point=-0.5, order=3)


def test_polinomios_cuadratico_y_cubico_son_exactos_en_su_grado():
    quad = calculate_taylor_series(
        "quadratic",
        {"coefficient_a": 2.0, "coefficient_b": -3.0, "coefficient_c": 1.0},
        center=-1.5,
        evaluation_point=4.0,
        order=2,
    )
    assert quad.absolute_error == pytest.approx(0.0, abs=1e-12)
    assert quad.truncation_error_bound == 0.0

    cubic_coeffs = {
        "coefficient_a": 1.0,
        "coefficient_b": -3.0,
        "coefficient_c": 0.0,
        "coefficient_d": 2.0,
    }
    # En orden 0 sobre [0, 2], f'(x) = 3x² - 6x alcanza su extremo interior en x = 1 (|f'(1)| = 3).
    cubic_o0 = calculate_taylor_series("cubic", cubic_coeffs, center=0.0, evaluation_point=2.0, order=0)
    assert cubic_o0.truncation_error_bound == pytest.approx(3.0 * 2.0)
    assert cubic_o0.absolute_error <= cubic_o0.truncation_error_bound

    cubic_o3 = calculate_taylor_series("cubic", cubic_coeffs, center=1.2, evaluation_point=-0.7, order=3)
    assert cubic_o3.absolute_error == pytest.approx(0.0, abs=1e-12)
    assert cubic_o3.truncation_error_bound == 0.0


@pytest.mark.parametrize("bad_order", [-1, 21, 1.5, True])
def test_orden_invalido_en_taylor(bad_order):
    coeffs = TAYLOR_FAMILIES["exponential"].coefficients
    with pytest.raises(ValueError, match="orden"):
        calculate_taylor_series("exponential", coeffs, 0.0, 1.0, bad_order)


def test_endpoints_api_de_taylor():
    catalog_res = api_request("GET", "/api/methods/taylor/functions")
    assert catalog_res.status_code == 200
    catalog = {item["id"]: item for item in catalog_res.json()}
    assert set(catalog) == {"exponential", "trigonometric", "cosine", "logarithmic", "quadratic", "cubic"}

    exp_item = catalog["exponential"]
    payload = {
        "family": "exponential",
        "coefficients": exp_item["coefficients"],
        "center": exp_item["center"],
        "evaluation_point": exp_item["evaluation_point"],
        "order": exp_item["order"],
    }
    solve_res = api_request("POST", "/api/methods/taylor", json=payload)
    assert solve_res.status_code == 200
    body = solve_res.json()
    assert body["approximation"] == pytest.approx(65 / 24)
    assert len(body["plot"]["x"]) == len(body["plot"]["exact_y"]) == len(body["plot"]["taylor_y"]) == 401
    assert len(body["plot"]["intermediate_curves"]) >= 1

    bad_domain = api_request(
        "POST",
        "/api/methods/taylor",
        json={
            "family": "logarithmic",
            "coefficients": catalog["logarithmic"]["coefficients"],
            "center": 1.0,
            "evaluation_point": 0.0,
            "order": 3,
        },
    )
    assert bad_domain.status_code == 422
    assert "mayor que 0" in bad_domain.json()["detail"]

    bad_order = api_request("POST", "/api/methods/taylor", json={**payload, "order": 25})
    assert bad_order.status_code == 422
    assert bad_order.json()["detail"][0]["loc"] == ["body", "order"]
