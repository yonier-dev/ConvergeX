// Lógica de página compartida por los métodos abiertos (Newton-Raphson y secante).
// Cada método aporta su solicitud a la API, sus valores iniciales, sus columnas y su gráfica.
import { listFamilies, sampleFunction } from '../api.js';
import { formatFamilyExpression, formatNumber } from '../format.js';
import { createFunctionPlot } from '../function-plot.js';

const SUBSCRIPTS = '₀₁₂₃₄₅₆₇₈₉';

export const subscript = (index) => String(index).replace(/\d/g, (digit) => SUBSCRIPTS[digit]);

const baseMessages = {
  exact_root: 'Convergió · raíz exacta',
  tolerance: 'Convergió · tolerancia alcanzada',
  iteration_limit: 'Sin convergencia · límite de iteraciones',
  invalid_step: 'Sin convergencia · la siguiente aproximación salió del dominio o del rango numérico',
};

// Marcadores de los valores iniciales sobre el eje x, antes de calcular.
export function initialMarkers(values, color) {
  const entries = values
    .map((value, index) => ({ value, label: `x${subscript(index)}` }))
    .filter(({ value }) => Number.isFinite(value));
  return {
    type: 'scatter', mode: 'markers+text',
    x: entries.map(({ value }) => value), y: entries.map(() => 0),
    text: entries.map(({ label }) => label), textposition: 'top center',
    textfont: { color: color('violet'), size: 12 },
    marker: { color: color('violet'), size: 9, symbol: 'circle-open', line: { width: 2 } },
    hovertemplate: '%{text} = %{x:.8g}<extra></extra>',
  };
}

// Puntos (xₙ, f(xₙ)) con líneas punteadas verticales desde el eje x.
export function iterateTraces(points, color) {
  return [{
    type: 'scatter', mode: 'lines', hoverinfo: 'skip',
    x: points.flatMap(([x]) => [x, x, null]),
    y: points.flatMap(([, y]) => [0, y, null]),
    line: { color: color('axis-zero'), width: 1, dash: 'dot' },
  }, {
    type: 'scatter', mode: 'markers',
    x: points.map(([x]) => x), y: points.map(([, y]) => y),
    text: points.map((_, index) => `x${subscript(index)}`),
    marker: { color: color('blue'), size: 8, line: { color: color('plot-background'), width: 1.5 } },
    hovertemplate: '%{text} = %{x:.9g}<br>f(%{text}) = %{y:.8g}<extra></extra>',
  }];
}

export async function initOpenMethod(config) {
  const form = document.querySelector('#method-form');
  const fields = document.querySelector('#function-fields');
  const select = document.querySelector('#family');
  const calculate = document.querySelector('#calculate');
  const example = document.querySelector('#example');
  const status = document.querySelector('#result-status');
  const error = document.querySelector('#form-error');
  const chartStatus = document.querySelector('#plot-status');
  const expression = document.querySelector('#current-expression');
  const derivativeExpression = document.querySelector('#current-derivative');
  const generalFormula = document.querySelector('#general-formula');
  const generalDerivative = document.querySelector('#general-derivative');
  const coefficientFields = document.querySelector('#coefficient-fields');
  const domainNote = document.querySelector('#domain-note');
  const resultValues = document.querySelector('#result-values');
  const history = document.querySelector('#history');
  const messages = { ...baseMessages, zero_slope: config.zeroSlopeMessage };
  const readInitial = () => config.initialFields.map((name) => form.elements[name].valueAsNumber);
  const chart = createFunctionPlot(
    document.querySelector('#function-plot'),
    document.querySelector('#plot-controls'),
    document.querySelector('#plot-root-legend'),
    (message) => { chartStatus.textContent = message; },
    {
      showInterval: false,
      overlay: (result, color) => config.overlay(result, color, readInitial()),
    },
  );
  let family;
  let sample;
  let result;
  let sampling;
  let calculation;
  let debounce;

  function graphParameters() {
    const coefficients = Object.fromEntries(Object.keys(family.coefficients).map(
      (key) => [key, form.elements[key].valueAsNumber],
    ));
    return {
      family: family.id,
      coefficients,
      lower_bound: form.elements.lower_bound.valueAsNumber,
      upper_bound: form.elements.upper_bound.valueAsNumber,
    };
  }

  // Avisa cuando los valores iniciales o las aproximaciones quedan fuera de la curva dibujada.
  function windowStatus() {
    if (!sample) return;
    const { points, parameters: { lower_bound: lower, upper_bound: upper } } = sample;
    const outside = (values) => values.some((value) => Number.isFinite(value) && (value < lower || value > upper));
    if (points.y.every((value) => value === null)) {
      chartStatus.textContent = 'No hay valores válidos para trazar en esta ventana.';
    } else if (result && outside([result.root, ...config.iterates(result)])) {
      chartStatus.textContent = 'Algunas aproximaciones quedan fuera de la ventana. Amplíala para ver la curva a su alrededor.';
    } else if (!result && outside(readInitial())) {
      chartStatus.textContent = 'Un valor inicial está fuera de la ventana de la gráfica. Amplíala para verlo sobre la curva.';
    } else if (family.domain_start !== null && lower <= family.domain_start) {
      chartStatus.textContent = domainNote.textContent;
    } else if (points.y.some((value) => value === null)) {
      chartStatus.textContent = 'Se omitieron los puntos fuera del dominio o del rango numérico.';
    } else {
      chartStatus.textContent = '';
    }
  }

  function clearResult() {
    calculation?.abort();
    calculation = null;
    result = null;
    calculate.disabled = false;
    calculate.removeAttribute('aria-disabled');
    calculate.textContent = 'Calcular raíz';
    status.textContent = 'Calcula la raíz para ver el resultado.';
    status.removeAttribute('data-state');
    error.textContent = '';
    resultValues.hidden = true;
    history.hidden = true;
  }

  function showResult() {
    document.querySelector('#root-label').textContent = result.converged ? 'Raíz aproximada' : 'Última aproximación';
    document.querySelector('#root').textContent = formatNumber(result.root);
    document.querySelector('#function-value').textContent = formatNumber(result.function_value);
    document.querySelector('#estimated-error').textContent = formatNumber(result.estimated_error);
    document.querySelector('#iterations').textContent = result.iterations;
    resultValues.hidden = false;

    const rows = result.history.map((step) => {
      const row = document.createElement('tr');
      const number = document.createElement('th');
      number.scope = 'row';
      number.textContent = step.iteration;
      row.append(number);
      config.columns(step).forEach((value, index) => {
        const cell = row.insertCell();
        cell.textContent = formatNumber(value);
        if (index === config.accentColumn) cell.className = 'cell-accent';
      });
      return row;
    });
    document.querySelector('#method-rows').replaceChildren(...rows);
    document.querySelector('#history-note').textContent = rows.length
      ? 'El error estimado es |xₙ₊₁ − xₙ|, la distancia entre dos aproximaciones consecutivas.'
      : 'Un valor inicial ya es una raíz exacta. No se necesitaron iteraciones.';
    document.querySelector('#table-wrapper').hidden = rows.length === 0;
    history.hidden = false;
  }

  function updateExpressions(coefficients) {
    expression.textContent = formatFamilyExpression(family.formula, coefficients);
    if (derivativeExpression) {
      derivativeExpression.textContent = formatFamilyExpression(family.derivative_formula, coefficients)
        .replace(/^f\(x\)/, 'f′(x)');
    }
  }

  function refreshGraph() {
    clearTimeout(debounce);
    sampling?.abort();
    sample = null;
    chart.draw(null, null);

    const parameters = graphParameters();
    updateExpressions(parameters.coefficients);
    const { lower_bound: lower, upper_bound: upper, coefficients } = parameters;
    if (![lower, upper, ...Object.values(coefficients)].every(Number.isFinite)) {
      chartStatus.textContent = 'Completa los coeficientes y la ventana de la gráfica para dibujar la función.';
      return;
    }
    if (lower >= upper) {
      chartStatus.textContent = 'El inicio de la ventana debe ser menor que el final.';
      return;
    }

    chartStatus.textContent = 'Actualizando la curva…';
    const controller = new AbortController();
    sampling = controller;
    debounce = setTimeout(async () => {
      try {
        const points = await sampleFunction(parameters, controller.signal);
        if (controller.signal.aborted) return;
        sample = { points, parameters };
        chart.draw(sample, result);
        windowStatus();
      } catch (failure) {
        if (!controller.signal.aborted) chartStatus.textContent = failure.message;
      }
    }, 180);
  }

  function loadExample(selected) {
    family = selected;
    generalFormula.textContent = `f(x) = ${family.formula}`;
    if (generalDerivative) generalDerivative.textContent = `f′(x) = ${family.derivative_formula}`;
    domainNote.hidden = true;
    if (family.domain_start !== null) {
      domainNote.textContent = `Dominio de la función: x > ${family.domain_start}.`;
      domainNote.hidden = false;
    } else if (family.id === 'trigonometric') {
      domainNote.textContent = 'Los ángulos se expresan en radianes.';
      domainNote.hidden = false;
    }

    const inputs = Object.entries(family.coefficients).map(([key, value]) => {
      const group = document.createElement('div');
      const label = document.createElement('label');
      const input = document.createElement('input');
      label.htmlFor = key;
      label.textContent = key.replace('coefficient_', '');
      input.id = input.name = key;
      input.type = 'number';
      input.step = 'any';
      input.required = true;
      input.value = value;
      group.append(label, input);
      return group;
    });
    coefficientFields.replaceChildren(...inputs);
    form.elements.lower_bound.value = family.lower_bound;
    form.elements.upper_bound.value = family.upper_bound;
    for (const [name, value] of Object.entries(config.defaults(family))) form.elements[name].value = value;
    form.elements.tolerance.value = form.elements.tolerance.defaultValue;
    form.elements.max_iterations.value = form.elements.max_iterations.defaultValue;
    clearResult();
    refreshGraph();
  }

  chart.draw(null, null);
  let catalog;
  try {
    catalog = await listFamilies();
  } catch (failure) {
    select.options[0].textContent = 'Familias no disponibles';
    error.textContent = failure.message;
    chartStatus.textContent = 'Recarga la página cuando la API esté disponible.';
    return;
  }

  select.replaceChildren(...catalog.map(({ id, name }) => new Option(name, id)));
  select.value = 'cubic';
  fields.disabled = false;
  example.disabled = false;
  loadExample(catalog.find(({ id }) => id === select.value));

  const resultOnlyFields = ['tolerance', 'max_iterations', ...config.initialFields];
  select.addEventListener('change', () => loadExample(catalog.find(({ id }) => id === select.value)));
  example.addEventListener('click', () => loadExample(family));
  form.addEventListener('input', ({ target }) => {
    if (target === select) return;
    clearResult();
    if (resultOnlyFields.includes(target.name)) {
      chart.draw(sample, null);
      windowStatus();
    } else {
      refreshGraph();
    }
  });

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (calculation) return;
    clearResult();
    chart.draw(sample, null);
    status.textContent = 'Calculando la raíz…';
    calculate.setAttribute('aria-disabled', 'true');
    calculate.textContent = 'Calculando…';
    const controller = new AbortController();
    calculation = controller;
    const { family: id, coefficients } = graphParameters();
    const initial = Object.fromEntries(config.initialFields.map((name) => [name, form.elements[name].valueAsNumber]));
    try {
      const response = await config.solve({
        family: id,
        coefficients,
        ...initial,
        tolerance: form.elements.tolerance.valueAsNumber,
        max_iterations: form.elements.max_iterations.valueAsNumber,
      }, controller.signal);
      if (controller.signal.aborted) return;
      result = response;
      showResult();
      status.textContent = messages[result.reason];
      status.dataset.state = result.converged ? 'success' : 'warning';
      chart.draw(sample, result);
      windowStatus();
    } catch (failure) {
      if (!controller.signal.aborted) {
        status.textContent = 'Corrige los parámetros para calcular la raíz.';
        error.textContent = failure.message;
      }
    } finally {
      if (calculation === controller) {
        calculation = null;
        calculate.removeAttribute('aria-disabled');
        calculate.textContent = 'Calcular raíz';
      }
    }
  });
}
