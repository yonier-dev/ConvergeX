import math

import pytest

from app.methods.secante import secant

REFERENCE_ROOT = 1.52137970680457


def cubic(x):
    return x**3 - x - 2


def test_convergencia_del_ejemplo_cubico():
    result = secant(cubic, 1, 2, 0.0001, 100)

    assert result.converged and result.reason == "tolerance"
    assert result.iterations == len(result.history) == 6
    assert result.root == pytest.approx(REFERENCE_ROOT, abs=1e-8)
    assert result.function_value == pytest.approx(cubic(result.root))
    assert result.estimated_error == result.history[-1].estimated_error <= 0.0001
    assert result.root == result.history[-1].next_x
    assert result.history[0].next_x == pytest.approx(4 / 3)


def test_cada_paso_usa_las_dos_ultimas_aproximaciones():
    result = secant(cubic, 1, 2, 1e-12, 100)
    previous = None
    for step in result.history:
        slope = (step.function_value - step.previous_function_value) / (step.x - step.previous_x)
        assert step.next_x == pytest.approx(step.x - step.function_value / slope, rel=1e-14)
        assert step.function_value == cubic(step.x)
        assert step.previous_function_value == cubic(step.previous_x)
        assert step.next_function_value == cubic(step.next_x)
        assert step.estimated_error == abs(step.next_x - step.x)
        if previous:
            assert (step.previous_x, step.x) == (previous.x, previous.next_x)
        previous = step


def test_valores_iniciales_sin_cambio_de_signo():
    # A diferencia de la bisección, x₀ y x₁ no tienen que encerrar la raíz.
    assert cubic(2) > 0 and cubic(3) > 0
    result = secant(cubic, 2, 3, 1e-8, 100)
    assert result.converged
    assert result.root == pytest.approx(REFERENCE_ROOT, abs=1e-8)


@pytest.mark.parametrize(("x0", "x1", "root"), [(2, 5, 2), (1, 2, 2)])
def test_raiz_exacta_en_un_valor_inicial(x0, x1, root):
    result = secant(lambda x: x - 2, x0, x1, 0.01, 100)
    assert (result.root, result.function_value, result.estimated_error) == (root, 0, 0)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 0 and result.history == []


def test_funcion_lineal_converge_en_un_paso():
    result = secant(lambda x: 2 * x - 6, 0, 10, 1e-12, 100)
    assert result.converged and result.reason == "exact_root"
    assert result.iterations == 1 and result.root == 3


def test_secante_horizontal_en_el_primer_paso():
    with pytest.raises(ValueError, match="son iguales"):
        secant(lambda x: x * x - 4, -1, 1, 0.01, 100)


def test_secante_horizontal_en_un_paso_posterior():
    # f(x) = x² − 4 con x₀ = −2.5, x₁ = 1 lleva a x₂ = −1 y f(1) = f(−1).
    result = secant(lambda x: x * x - 4, -2.5, 1, 1e-6, 100)
    assert not result.converged and result.reason == "zero_slope"
    assert result.iterations == 1 and result.root == -1


def test_salto_fuera_del_dominio_en_el_primer_paso():
    def logarithm(x):
        return math.log(x) - 1

    # La secante entre x₀ = 10 y x₁ = 20 corta el eje x en x₂ ≈ −8.8, donde ln no existe.
    with pytest.raises(ValueError, match="primera iteración"):
        secant(logarithm, 10, 20, 1e-6, 100)


@pytest.mark.parametrize(("x0", "x1"), [(1, 1), (2.5, 2.5)])
def test_valores_iniciales_iguales(x0, x1):
    with pytest.raises(ValueError, match="distintos"):
        secant(cubic, x0, x1, 0.01, 100)


@pytest.mark.parametrize(("x0", "x1"), [(math.inf, 2), (1, math.nan)])
def test_valores_iniciales_no_finitos(x0, x1):
    with pytest.raises(ValueError, match="finitos"):
        secant(cubic, x0, x1, 0.01, 100)


@pytest.mark.parametrize("tolerance", [0, -0.01, math.inf, math.nan])
def test_tolerancia_invalida(tolerance):
    with pytest.raises(ValueError, match="tolerancia"):
        secant(cubic, 1, 2, tolerance, 100)


@pytest.mark.parametrize("maximum", [0, 1001, 1.5, True])
def test_maximo_invalido(maximum):
    with pytest.raises(ValueError, match="máximo de iteraciones"):
        secant(cubic, 1, 2, 0.01, maximum)


def test_limite_de_iteraciones():
    result = secant(cubic, 1, 2, 1e-12, 2)
    assert not result.converged and result.reason == "iteration_limit"
    assert result.iterations == 2
