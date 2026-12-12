import math

import pytest

from app.methods.functions import FAMILIES, family_derivative, family_function
from app.methods.newton_raphson import newton_raphson

REFERENCE_ROOT = 1.52137970680457


def cubic(x):
    return x**3 - x - 2


def cubic_derivative(x):
    return 3 * x**2 - 1


def test_convergencia_del_ejemplo_cubico():
    result = newton_raphson(cubic, cubic_derivative, 2, 0.0001, 100)

    assert result.converged and result.reason == "tolerance"
    assert result.iterations == len(result.history) == 4
    assert result.root == pytest.approx(REFERENCE_ROOT, abs=1e-8)
    assert result.function_value == pytest.approx(cubic(result.root))
    assert result.estimated_error == result.history[-1].estimated_error <= 0.0001
    assert result.root == result.history[-1].next_x
    assert result.history[0].next_x == pytest.approx(1.6363636363636362)


def test_cada_paso_aplica_la_formula_de_newton():
    result = newton_raphson(cubic, cubic_derivative, 2, 1e-12, 100)
    previous = None
    for step in result.history:
        assert step.function_value == cubic(step.x)
        assert step.derivative_value == cubic_derivative(step.x)
        assert step.next_x == step.x - step.function_value / step.derivative_value
        assert step.next_function_value == cubic(step.next_x)
        assert step.estimated_error == abs(step.next_x - step.x)
        if previous:
            assert step.x == previous.next_x
        previous = step


def test_convergencia_cuadratica_es_mas_rapida_que_biseccion():
    # Bisección necesita 14 pasos en [1, 2] con la misma tolerancia.
    result = newton_raphson(cubic, cubic_derivative, 1.5, 0.0001, 100)
    assert result.converged and result.iterations == 3


def test_raiz_exacta_en_el_valor_inicial():
    result = newton_raphson(lambda x: x - 2, lambda x: 1, 2, 0.01, 100)
    assert (result.root, result.function_value, result.estimated_error) == (2, 0, 0)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 0 and result.history == []


def test_raiz_exacta_tras_un_paso():
    result = newton_raphson(lambda x: 2 * x - 6, lambda x: 2, 10, 1e-12, 100)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 1 and result.root == 3


def test_derivada_nula_en_el_valor_inicial():
    with pytest.raises(ValueError, match="derivada se anula"):
        newton_raphson(lambda x: x * x - 4, lambda x: 2 * x, 0, 0.01, 100)


def test_derivada_nula_en_un_paso_posterior():
    # f(x) = x³ − 3x + 3 con x₀ = 0 lleva a x₁ = 1, donde f′(1) = 0.
    result = newton_raphson(lambda x: x**3 - 3 * x + 3, lambda x: 3 * x * x - 3, 0, 1e-6, 100)
    assert not result.converged and result.reason == "zero_slope"
    assert result.iterations == 1 and result.root == 1


def test_ciclo_sin_convergencia_llega_al_limite():
    # f(x) = x³ − 2x + 2 con x₀ = 0 oscila entre 0 y 1.
    result = newton_raphson(lambda x: x**3 - 2 * x + 2, lambda x: 3 * x * x - 2, 0, 1e-6, 20)
    assert not result.converged and result.reason == "iteration_limit"
    assert result.iterations == 20
    assert {step.x for step in result.history} == {0, 1}


def test_salto_fuera_del_dominio_en_el_primer_paso():
    function = family_function("logarithmic", FAMILIES["logarithmic"].coefficients)
    derivative = family_derivative("logarithmic", FAMILIES["logarithmic"].coefficients)
    # x₁ = x₀·(2 − ln x₀) es negativo cuando x₀ > e².
    with pytest.raises(ValueError, match="primera iteración"):
        newton_raphson(function, derivative, 10, 1e-6, 100)


def test_desbordamiento_en_el_primer_paso():
    coefficients = FAMILIES["exponential"].coefficients
    function = family_function("exponential", coefficients)
    derivative = family_derivative("exponential", coefficients)
    # Desde x₀ = −7 la tangente es casi horizontal: x₁ ≈ 3282 y e^x₁ se desborda.
    with pytest.raises(ValueError, match="primera iteración"):
        newton_raphson(function, derivative, -7, 1e-6, 100)


def test_salto_invalido_en_un_paso_posterior_conserva_el_historial():
    def bounded_arctangent(x):
        if abs(x) > 10:
            raise ValueError("fuera del dominio")
        return math.atan(x)

    # Con arctan(x) y x₀ = 1.5 las aproximaciones oscilan y se alejan de la raíz 0.
    result = newton_raphson(bounded_arctangent, lambda x: 1 / (1 + x * x), 1.5, 1e-6, 100)
    assert not result.converged and result.reason == "invalid_step"
    assert result.iterations == len(result.history) == 3
    assert [abs(step.x) < abs(step.next_x) for step in result.history] == [True] * 3
    assert result.root == result.history[-1].next_x


@pytest.mark.parametrize("tolerance", [0, -0.01, math.inf, math.nan])
def test_tolerancia_invalida(tolerance):
    with pytest.raises(ValueError, match="tolerancia"):
        newton_raphson(cubic, cubic_derivative, 2, tolerance, 100)


@pytest.mark.parametrize("maximum", [0, 1001, 1.5, True])
def test_maximo_invalido(maximum):
    with pytest.raises(ValueError, match="máximo de iteraciones"):
        newton_raphson(cubic, cubic_derivative, 2, 0.01, maximum)


@pytest.mark.parametrize("x0", [math.inf, -math.inf, math.nan])
def test_valor_inicial_invalido(x0):
    with pytest.raises(ValueError, match="valor inicial"):
        newton_raphson(cubic, cubic_derivative, x0, 0.01, 100)


def test_limite_de_iteraciones():
    result = newton_raphson(cubic, cubic_derivative, 2, 1e-12, 1)
    assert not result.converged and result.reason == "iteration_limit"
    assert result.iterations == 1
    assert result.estimated_error == pytest.approx(4 / 11)


def test_evaluacion_no_finita():
    with pytest.raises(ValueError, match="valor finito"):
        newton_raphson(lambda x: math.nan, lambda x: 1, 1, 0.01, 5)


@pytest.mark.parametrize("identifier", list(FAMILIES))
def test_derivadas_del_catalogo_coinciden_con_diferencias_centrales(identifier):
    family = FAMILIES[identifier]
    function = family_function(identifier, family.coefficients)
    derivative = family_derivative(identifier, family.coefficients)
    lower, upper = family.interval
    h = 1e-6
    for index in range(1, 10):
        x = lower + (upper - lower) * index / 10
        numeric = (function(x + h) - function(x - h)) / (2 * h)
        assert derivative(x) == pytest.approx(numeric, rel=1e-6, abs=1e-6)
