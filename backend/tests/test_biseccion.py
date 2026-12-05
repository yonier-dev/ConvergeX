import math

import pytest

from app.methods.biseccion import bisection


def cubic(x):
    return x**3 - x - 2


def test_convergencia_y_cota_de_error():
    tolerance = 0.0001
    result = bisection(cubic, 1, 2, tolerance, 100)
    reference_root = 1.52137970680457

    assert result.converged
    assert result.reason == "tolerance"
    assert abs(result.root - reference_root) <= result.estimated_error <= tolerance
    assert result.function_value == pytest.approx(cubic(result.root))
    assert result.iterations == len(result.history) == 14
    assert result.root == result.history[-1].midpoint
    for step in result.history:
        assert step.a < step.midpoint < step.b
        assert cubic(step.a) < 0 < cubic(step.b)
        assert step.estimated_error == (step.b - step.a) / 2


@pytest.mark.parametrize(("a", "b"), [(2, 3), (-3, -2)])
def test_extremos_sin_cambio_de_signo(a, b):
    with pytest.raises(ValueError, match="mismo signo"):
        bisection(cubic, a, b, 0.01, 100)


@pytest.mark.parametrize(("a", "b"), [(2, 3), (1, 2)])
def test_raiz_exacta_en_extremo(a, b):
    result = bisection(lambda x: x - 2, a, b, 0.01, 100)
    assert (result.root, result.function_value, result.estimated_error) == (2, 0, 0)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 0 and result.history == []


def test_raiz_exacta_en_punto_medio():
    result = bisection(lambda x: x, -1, 1, 1e-10, 1)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 1
    assert result.root == result.history[0].estimated_error == 0


@pytest.mark.parametrize("tolerance", [0, -0.01, math.inf, math.nan])
def test_tolerancia_invalida(tolerance):
    with pytest.raises(ValueError, match="tolerancia"):
        bisection(cubic, 1, 2, tolerance, 100)


@pytest.mark.parametrize(("a", "b"), [(2, 1), (1, 1), (-math.inf, 2), (1, math.nan)])
def test_intervalo_invalido(a, b):
    with pytest.raises(ValueError, match="extremo inferior"):
        bisection(cubic, a, b, 0.01, 100)


@pytest.mark.parametrize("maximum", [0, 1001, 1.5, True])
def test_maximo_invalido(maximum):
    with pytest.raises(ValueError, match="máximo de iteraciones"):
        bisection(cubic, 1, 2, 0.01, maximum)


def test_limite_de_iteraciones():
    result = bisection(cubic, 1, 2, 0.0001, 1)
    assert not result.converged and result.reason == "iteration_limit"
    assert result.iterations == 1 and result.estimated_error == 0.5


def test_precision_de_extremos_adyacentes():
    b = math.nextafter(1.0, math.inf)
    result = bisection(lambda x: -1 if x == 1 else 1, 1, b, 1e-20, 100)
    assert not result.converged and result.reason == "precision_limit"
    assert result.estimated_error == b - 1


def test_intervalo_amplio_con_punto_medio_finito():
    result = bisection(lambda x: x, -1.7e308, 1.7e308, 0.01, 5)
    assert result.converged and result.root == 0


def test_evaluacion_no_finita():
    with pytest.raises(ValueError, match="valor finito"):
        bisection(lambda x: math.nan, -1, 1, 0.01, 5)
