"""Pruebas de API para Newton-Raphson y secante."""

import pytest

from test_api import family_examples, request

NEWTON_URL = "/api/methods/newton-raphson"
SECANT_URL = "/api/methods/secant"
CUBIC = {"coefficient_a": 1, "coefficient_b": 0, "coefficient_c": -1, "coefficient_d": -2}
NEWTON_EXAMPLE = {
    "family": "cubic",
    "coefficients": CUBIC,
    "x0": 2,
    "tolerance": 0.0001,
    "max_iterations": 100,
}
SECANT_EXAMPLE = {
    "family": "cubic",
    "coefficients": CUBIC,
    "x0": 1,
    "x1": 2,
    "tolerance": 0.0001,
    "max_iterations": 100,
}
ROOTS = {
    "quadratic": 2.0,
    "cubic": 1.5213797068,
    "exponential": 1.0986122887,
    "logarithmic": 2.7182818285,
    "trigonometric": 0.5235987756,
}


def test_rutas_documentadas():
    paths = request("GET", "/openapi.json").json()["paths"]
    assert NEWTON_URL in paths and SECANT_URL in paths


def test_catalogo_incluye_la_derivada():
    examples = family_examples()
    assert examples["cubic"]["derivative_formula"] == "3·a·x² + 2·b·x + c"
    assert all(example["derivative_formula"] for example in examples.values())


def test_resultado_de_newton_raphson():
    response = request("POST", NEWTON_URL, json=NEWTON_EXAMPLE)
    assert response.status_code == 200
    result = response.json()
    assert result["converged"] is True and result["reason"] == "tolerance"
    assert result["iterations"] == len(result["history"]) == 4
    assert result["root"] == pytest.approx(1.52138, abs=0.0001)
    step = result["history"][0]
    assert (step["x"], step["function_value"], step["derivative_value"]) == (2, 4, 11)
    assert step["next_x"] == pytest.approx(18 / 11)


def test_resultado_de_secante():
    response = request("POST", SECANT_URL, json=SECANT_EXAMPLE)
    assert response.status_code == 200
    result = response.json()
    assert result["converged"] is True and result["reason"] == "tolerance"
    assert result["iterations"] == len(result["history"]) == 6
    assert result["root"] == pytest.approx(1.52138, abs=0.0001)
    step = result["history"][0]
    assert (step["previous_x"], step["x"]) == (1, 2)
    assert step["next_x"] == pytest.approx(4 / 3)


@pytest.mark.parametrize("identifier", list(ROOTS))
def test_newton_converge_en_las_cinco_familias(identifier):
    example = family_examples()[identifier]
    x0 = (example["lower_bound"] + example["upper_bound"]) / 2
    response = request("POST", NEWTON_URL, json={
        "family": identifier, "coefficients": example["coefficients"],
        "x0": x0, "tolerance": 1e-8, "max_iterations": 100,
    })
    assert response.status_code == 200
    result = response.json()
    assert result["converged"]
    assert result["root"] == pytest.approx(ROOTS[identifier], abs=1e-8, rel=0)


@pytest.mark.parametrize("identifier", list(ROOTS))
def test_secante_converge_en_las_cinco_familias(identifier):
    example = family_examples()[identifier]
    response = request("POST", SECANT_URL, json={
        "family": identifier, "coefficients": example["coefficients"],
        "x0": example["lower_bound"], "x1": example["upper_bound"],
        "tolerance": 1e-8, "max_iterations": 100,
    })
    assert response.status_code == 200
    result = response.json()
    assert result["converged"]
    assert result["root"] == pytest.approx(ROOTS[identifier], abs=1e-8, rel=0)


def test_limite_de_iteraciones_es_un_resultado():
    for url, example in ((NEWTON_URL, NEWTON_EXAMPLE), (SECANT_URL, SECANT_EXAMPLE)):
        response = request("POST", url, json={**example, "max_iterations": 1})
        assert response.status_code == 200
        assert response.json()["reason"] == "iteration_limit"


@pytest.mark.parametrize(
    ("url", "body", "message"),
    [
        (NEWTON_URL, {**NEWTON_EXAMPLE, "family": "quadratic",
                      "coefficients": {"coefficient_a": 1, "coefficient_b": 0, "coefficient_c": -4},
                      "x0": 0}, "derivada se anula"),
        (NEWTON_URL, {**NEWTON_EXAMPLE, "family": "logarithmic",
                      "coefficients": {"coefficient_a": 1, "coefficient_b": -1},
                      "x0": 10}, "primera iteración"),
        (NEWTON_URL, {**NEWTON_EXAMPLE, "family": "logarithmic",
                      "coefficients": {"coefficient_a": 1, "coefficient_b": -1},
                      "x0": -1}, "solo está definida"),
        (NEWTON_URL, {**NEWTON_EXAMPLE, "family": "unknown"}, "familia"),
        (SECANT_URL, {**SECANT_EXAMPLE, "x1": 1}, "distintos"),
        (SECANT_URL, {**SECANT_EXAMPLE, "family": "quadratic",
                      "coefficients": {"coefficient_a": 1, "coefficient_b": 0, "coefficient_c": -4},
                      "x0": -1, "x1": 1}, "son iguales"),
        (SECANT_URL, {**SECANT_EXAMPLE, "coefficients": {"coefficient_a": 1}}, "Faltan"),
    ],
)
def test_errores_del_metodo(url, body, message):
    response = request("POST", url, json=body)
    assert response.status_code == 422
    detail = response.json()["detail"]
    text = detail if isinstance(detail, str) else " ".join(item["msg"] for item in detail)
    assert message in text


@pytest.mark.parametrize(
    ("url", "example", "field", "value"),
    [
        (NEWTON_URL, NEWTON_EXAMPLE, "x0", "2"),
        (NEWTON_URL, NEWTON_EXAMPLE, "x0", True),
        (NEWTON_URL, NEWTON_EXAMPLE, "tolerance", 0),
        (SECANT_URL, SECANT_EXAMPLE, "x1", None),
        (SECANT_URL, SECANT_EXAMPLE, "max_iterations", 1001),
    ],
)
def test_validacion_de_campos(url, example, field, value):
    response = request("POST", url, json={**example, field: value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_campos_no_admitidos():
    response = request("POST", NEWTON_URL, json={**NEWTON_EXAMPLE, "x1": 3})
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"
