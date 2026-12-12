import asyncio

import httpx
import pytest

from app.main import app

URL = "/api/methods/bisection"
EXAMPLE = {
    "expression": "x^3 - x - 2",
    "a": 1,
    "b": 2,
    "tolerance": 0.0001,
    "max_iterations": 100,
}


def request(method, path, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_health_y_documentacion():
    assert request("GET", "/api/health").json() == {"status": "ok"}
    assert request("GET", "/docs").status_code == 200
    assert URL in request("GET", "/openapi.json").json()["paths"]


def test_resultado_de_biseccion():
    response = request("POST", URL, json=EXAMPLE)
    assert response.status_code == 200
    result = response.json()
    assert result["converged"] is True
    assert result["root"] == pytest.approx(1.52138, abs=0.0001)
    assert result["iterations"] == len(result["history"])
    assert result["history"][-1]["estimated_error"] == result["estimated_error"]


def test_limite_de_iteraciones_es_un_resultado():
    response = request("POST", URL, json={**EXAMPLE, "max_iterations": 1})
    assert response.status_code == 200
    assert response.json()["converged"] is False


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"a": 2, "b": 3}, "mismo signo"),
        ({"a": 2, "b": 1}, "extremo inferior"),
        ({"expression": "1/(x-1.5)"}, "División por cero"),
        ({"expression": "open(x)"}, "no permitidos"),
    ],
)
def test_errores_del_metodo(changes, message):
    response = request("POST", URL, json={**EXAMPLE, **changes})
    assert response.status_code == 422
    assert message in response.json()["detail"]


@pytest.mark.parametrize(
    ("field", "value"),
    [("tolerance", 0), ("max_iterations", 1001), ("max_iterations", True), ("a", "1"), ("a", True)],
)
def test_validacion_de_campos(field, value):
    response = request("POST", URL, json={**EXAMPLE, field: value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ('{"expression":"x","a":1e999,"b":2,"tolerance":0.01,"max_iterations":100}', "a"),
        ('{"expression":"x","a":NaN,"b":2,"tolerance":0.01,"max_iterations":100}', "a"),
        ('{"a":}', None),
    ],
)
def test_cuerpos_invalidos(body, field):
    response = request("POST", URL, content=body, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    detail = response.json()["detail"][0]
    if field:
        assert detail["loc"] == ["body", field]
    else:
        assert detail["type"] == "json_invalid"


def family_examples():
    response = request("GET", "/api/functions")
    assert response.status_code == 200
    return {family["id"]: family for family in response.json()}


def family_parameters(example):
    return {
        "family": example["id"],
        **{key: example[key] for key in ("coefficients", "lower_bound", "upper_bound")},
    }


@pytest.mark.parametrize(
    ("identifier", "root"),
    [
        ("quadratic", 2.0),
        ("cubic", 1.5213797068),
        ("exponential", 1.0986122887),
        ("logarithmic", 2.7182818285),
        ("trigonometric", 0.5235987756),
    ],
)
def test_catalogo_y_convergencia_de_las_cinco_familias(identifier, root):
    examples = family_examples()
    assert set(examples) == {"quadratic", "cubic", "exponential", "logarithmic", "trigonometric"}
    parameters = family_parameters(examples[identifier])
    tolerance = 1e-8
    response = request("POST", URL, json={**parameters, "tolerance": tolerance, "max_iterations": 100})
    assert response.status_code == 200
    result = response.json()
    assert result["converged"]
    assert result["estimated_error"] <= tolerance
    assert result["root"] == pytest.approx(root, abs=tolerance, rel=0)


def test_coeficientes_personalizados_y_raiz_exacta_en_extremo():
    parameters = {
        "family": "quadratic",
        "coefficients": {"coefficient_a": 0, "coefficient_b": 2, "coefficient_c": -6},
        "lower_bound": 1,
        "upper_bound": 3,
    }
    response = request("POST", URL, json={**parameters, "tolerance": 1e-6, "max_iterations": 10})
    assert response.status_code == 200
    result = response.json()
    assert result["root"] == 3
    assert result["estimated_error"] == result["iterations"] == 0
    assert result["reason"] == "exact_root"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"family": "unknown"}, "familia"),
        ({"coefficients": {"coefficient_a": 1, "coefficient_z": 2}}, "requiere los coeficientes"),
        ({"coefficients": {"coefficient_a": True, "coefficient_b": -1}}, "Coeficientes"),
        ({"lower_bound": 0}, "solo está definida"),
        ({"lower_bound": 1, "upper_bound": 2}, "mismo signo"),
        ({"lower_bound": 4}, "extremo inferior"),
    ],
)
def test_validacion_por_familia(changes, message):
    parameters = family_parameters(family_examples()["logarithmic"])
    response = request(
        "POST", URL, json={**parameters, "max_iterations": 100, "tolerance": 1e-6, **changes},
    )
    assert response.status_code == 422
    detail = response.json()["detail"]
    if isinstance(detail, list):
        assert detail[0]["loc"] == ["body", "coefficients", "coefficient_a"]
    else:
        assert message in detail


def test_limite_por_familia():
    parameters = family_parameters(family_examples()["quadratic"])
    response = request("POST", URL, json={**parameters, "tolerance": 1e-6, "max_iterations": 1})
    assert response.status_code == 200
    result = response.json()
    assert not result["converged"]
    assert result["reason"] == "iteration_limit"


def test_muestreo_cartesiano_con_extremos_exactos():
    parameters = family_parameters(family_examples()["quadratic"])
    response = request("POST", "/api/functions/sample", json=parameters)
    assert response.status_code == 200
    points = response.json()
    assert 2 < len(points["x"]) == len(points["y"]) <= 500
    assert points["x"] == sorted(points["x"])
    assert points["x"][0] < 0 < 3 < points["x"][-1]
    assert points["endpoint_values"] == [-4, 5]
    assert points["y"] == pytest.approx([x * x - 4 for x in points["x"]])


def test_muestreo_logaritmico_deja_huecos_fuera_del_dominio():
    parameters = family_parameters(family_examples()["logarithmic"])
    response = request("POST", "/api/functions/sample", json={**parameters, "lower_bound": -1})
    assert response.status_code == 200
    points = response.json()
    assert points["endpoint_values"][0] is None
    assert any(y is not None for y in points["y"])
    for x, y in zip(points["x"], points["y"]):
        assert (y is None) == (x <= 0)


def test_muestreo_evitar_desbordamientos_y_rechazar_intervalo_invertido():
    parameters = family_parameters(family_examples()["exponential"])
    response = request("POST", "/api/functions/sample", json={**parameters, "upper_bound": 1000})
    assert response.status_code == 200
    points = response.json()
    assert points["endpoint_values"] == [-2, None]
    assert any(y is not None for y in points["y"])
    assert points["y"][-1] is None

    response = request("POST", "/api/functions/sample", json={**parameters, "lower_bound": 2})
    assert response.status_code == 422


@pytest.mark.parametrize(("kind", "first", "second", "expected"), [
    ("absolute", 10, 9, 1),
    ("relative", -10, -9, 0.1),
    ("percentage", 10, 9, 10),
    ("approx_absolute", 8, 10, 2),
    ("approx_relative", 8, 10, 0.2),
    ("bound", 1, 2, 0.5),
])
def test_calculos_de_error(kind, first, second, expected):
    response = request("POST", "/api/errors/calculate", json={
        "kind": kind, "first": first, "second": second, "bracket_confirmed": True,
    })
    assert response.status_code == 200
    result = response.json()
    assert result["result"] == pytest.approx(expected)
    assert result["formula"] and result["substitution"]


@pytest.mark.parametrize(("kind", "first", "second", "confirmed"), [
    ("relative", 0, 0, False),
    ("percentage", 0, 1, False),
    ("approx_relative", 1, 0, False),
    ("bound", 1, 2, False),
    ("bound", 2, 1, True),
    ("absolute", "1", 0, False),
    ("absolute", 1e308, -1e308, False),
])
def test_calculos_de_error_invalidos(kind, first, second, confirmed):
    response = request("POST", "/api/errors/calculate", json={
        "kind": kind, "first": first, "second": second, "bracket_confirmed": confirmed,
    })
    assert response.status_code == 422
