import { listFamilies, sampleFunction, solveBisection } from '../api.js';
import { createFunctionPlot } from '../function-plot.js';

const statusMessages = {
  exact_root: 'Convergió · raíz exacta',
  tolerance: 'Convergió · tolerancia alcanzada',
  iteration_limit: 'Sin convergencia · límite de iteraciones',
  precision_limit: 'Sin convergencia · límite de precisión numérica',
};

const decimalFormat = new Intl.NumberFormat('es-CO', {
  maximumSignificantDigits: 12,
  useGrouping: false,
});
const scientificFormat = new Intl.NumberFormat('es-CO', {
  notation: 'scientific',
  maximumSignificantDigits: 8,
});

function format(value) {
  const magnitude = Math.abs(value);
  const formatter = (magnitude > 0 && magnitude < 0.001) || magnitude >= 1e9
    ? scientificFormat
    : decimalFormat;
  return formatter.format(value === 0 ? 0 : value);
}

function formatExpression(formula, coefficients) {
  return 'f(x) = ' + formula.replace(/( \+ )?\b([abcd])\b/g, (_, plus, key) => {
    const value = coefficients[`coefficient_${key}`];
    if (!Number.isFinite(value)) return `${plus ?? ''}${key}`;
    if (plus) return value < 0 ? ` − ${format(-value)}` : ` + ${format(value)}`;
    return value < 0 ? `(${format(value)})` : format(value);
  });
}

function showResult(result) {
  document.querySelector('#root-label').textContent = result.converged ? 'Raíz aproximada' : 'Última aproximación';
  document.querySelector('#root').textContent = format(result.root);
  document.querySelector('#function-value').textContent = format(result.function_value);
  document.querySelector('#estimated-error').textContent = format(result.estimated_error);
  document.querySelector('#iterations').textContent = result.iterations;
  document.querySelector('#result-values').hidden = false;

  const rows = result.history.map((step) => {
    const row = document.createElement('tr');
    const number = document.createElement('th');
    number.scope = 'row';
    number.textContent = step.iteration;
    row.append(number);
    for (const value of [step.a, step.b, step.midpoint, step.function_value, step.estimated_error]) {
      row.insertCell().textContent = format(value);
    }
    return row;
  });
  document.querySelector('#iteration-rows').replaceChildren(...rows);
  document.querySelector('#history-note').textContent = rows.length
    ? 'El error acota la distancia entre el punto medio y la raíz.'
    : 'Se encontró una raíz en un extremo. No se necesitaron iteraciones.';
  document.querySelector('#table-wrapper').hidden = rows.length === 0;
  document.querySelector('#history').hidden = false;
}

export async function initBisection() {
  const form = document.querySelector('#bisection-form');
  const fields = document.querySelector('#function-fields');
  const select = document.querySelector('#family');
  const calculate = document.querySelector('#calculate');
  const example = document.querySelector('#example');
  const status = document.querySelector('#result-status');
  const error = document.querySelector('#form-error');
  const chartStatus = document.querySelector('#plot-status');
  const expression = document.querySelector('#current-expression');
  const generalFormula = document.querySelector('#general-formula');
  const coefficientFields = document.querySelector('#coefficient-fields');
  const domainNote = document.querySelector('#domain-note');
  const resultValues = document.querySelector('#result-values');
  const history = document.querySelector('#history');
  const chart = createFunctionPlot(
    document.querySelector('#function-plot'),
    document.querySelector('#plot-controls'),
    document.querySelector('#plot-root-legend'),
    (message) => { chartStatus.textContent = message; },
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

  function refreshGraph() {
    clearTimeout(debounce);
    sampling?.abort();
    sample = null;
    chart.draw(null, null);

    const parameters = graphParameters();
    expression.textContent = formatExpression(family.formula, parameters.coefficients);
    const { lower_bound: lower, upper_bound: upper, coefficients } = parameters;
    if (![lower, upper, ...Object.values(coefficients)].every(Number.isFinite)) {
      chartStatus.textContent = 'Completa los coeficientes y los extremos para dibujar la función.';
      return;
    }
    if (lower >= upper) {
      chartStatus.textContent = 'El extremo inferior debe ser menor que el extremo superior.';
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
        if (points.y.every((value) => value === null)) {
          chartStatus.textContent = 'No hay valores válidos para trazar en este intervalo.';
        } else if (family.domain_start !== null && lower <= family.domain_start) {
          chartStatus.textContent = domainNote.textContent;
        } else if (points.y.some((value) => value === null)) {
          chartStatus.textContent = 'Se omitieron los puntos fuera del dominio o del rango numérico.';
        } else {
          chartStatus.textContent = '';
        }
      } catch (failure) {
        if (!controller.signal.aborted) chartStatus.textContent = failure.message;
      }
    }, 180);
  }

  function loadExample(selected) {
    family = selected;
    generalFormula.textContent = `f(x) = ${family.formula}`;
    domainNote.hidden = true;
    if (family.domain_start !== null) {
      domainNote.textContent = `Dominio de la función: x > ${family.domain_start}.`;
      domainNote.hidden = false;
    } else if (family.id === 'trigonometric') {
      domainNote.textContent = 'Los ángulos se expresan en radianes.';
      domainNote.hidden = false;
    }

    const fields = Object.entries(family.coefficients).map(([key, value]) => {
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
    coefficientFields.replaceChildren(...fields);
    form.elements.lower_bound.value = family.lower_bound;
    form.elements.upper_bound.value = family.upper_bound;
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

  select.addEventListener('change', () => loadExample(catalog.find(({ id }) => id === select.value)));
  example.addEventListener('click', () => loadExample(family));
  form.addEventListener('input', ({ target }) => {
    if (target === select) return;
    clearResult();
    if (target.matches('#tolerance, #max_iterations')) chart.draw(sample, null);
    else refreshGraph();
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
    try {
      const response = await solveBisection({
        ...graphParameters(),
        tolerance: form.elements.tolerance.valueAsNumber,
        max_iterations: form.elements.max_iterations.valueAsNumber,
      }, controller.signal);
      if (controller.signal.aborted) return;
      result = response;
      showResult(result);
      status.textContent = statusMessages[result.reason];
      status.dataset.state = result.converged ? 'success' : 'warning';
      chart.draw(sample, result);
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
