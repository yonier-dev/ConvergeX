import { listTaylorFamilies, solveTaylor } from '../api.js';
import { formatFamilyExpression, formatNumber, formatPercent } from '../format.js';
import { createTaylorPlot } from './taylor-plot.js';

const SUBSCRIPTS = '₀₁₂₃₄₅₆₇₈₉';
const SUPERSCRIPTS = '⁰¹²³⁴⁵⁶⁷⁸⁹';

function toSubscript(value) {
  return String(value).replace(/\d/g, (digit) => SUBSCRIPTS[Number(digit)]);
}

function toSuperscript(value) {
  return String(value).replace(/\d/g, (digit) => SUPERSCRIPTS[Number(digit)]);
}

function buildTaylorPolynomial(center, coefficients) {
  const order = coefficients.length - 1;
  const label = `T${toSubscript(order)}(x)`;
  const basis = center === 0
    ? 'x'
    : center > 0
      ? `(x − ${formatNumber(center, { compact: true })})`
      : `(x + ${formatNumber(Math.abs(center), { compact: true })})`;

  const parts = [];
  for (let k = 0; k < coefficients.length; k += 1) {
    const coeff = coefficients[k];
    if (!Number.isFinite(coeff) || coeff === 0) continue;

    const absCoeff = Math.abs(coeff);
    const isFirst = parts.length === 0;
    const signPrefix = isFirst
      ? (coeff < 0 ? '−' : '')
      : (coeff < 0 ? ' − ' : ' + ');

    if (k === 0) {
      parts.push(`${signPrefix}${formatNumber(absCoeff, { compact: true })}`);
      continue;
    }

    const power = k === 1 ? basis : `${basis}${toSuperscript(k)}`;
    const factor = Math.abs(absCoeff - 1) < 1e-12
      ? power
      : `${formatNumber(absCoeff, { compact: true })}·${power}`;
    parts.push(`${signPrefix}${factor}`);
  }

  return `${label} = ${parts.length ? parts.join('') : '0'}`;
}

export async function initTaylor() {
  const form = document.querySelector('#taylor-form');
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
  const polyContainer = document.querySelector('#polynomial-container');
  const polyExpression = document.querySelector('#polynomial-expression');
  const history = document.querySelector('#history');
  const tableRows = document.querySelector('#taylor-rows');

  const chart = createTaylorPlot(
    document.querySelector('#taylor-plot'),
    document.querySelector('#plot-controls'),
    document.querySelector('#legend-partials'),
    document.querySelector('#legend-error-bar'),
    (message) => { chartStatus.textContent = message; },
  );

  let family;
  let calculation;

  function currentParameters() {
    const coefficients = Object.fromEntries(
      Object.keys(family.coefficients).map((key) => [key, form.elements[key].valueAsNumber]),
    );
    return {
      family: family.id,
      coefficients,
      center: form.elements.center.valueAsNumber,
      evaluation_point: form.elements.evaluation_point.valueAsNumber,
      order: form.elements.order.valueAsNumber,
    };
  }

  function updateFormulaHeading() {
    if (!family) return;
    const coefficients = Object.fromEntries(
      Object.keys(family.coefficients).map((key) => [key, form.elements[key]?.valueAsNumber]),
    );
    expression.textContent = formatFamilyExpression(family.formula, coefficients);
  }

  function clearFeedback() {
    calculation?.abort();
    calculation = null;
    calculate.disabled = false;
    calculate.removeAttribute('aria-disabled');
    calculate.textContent = 'Calcular serie';
    error.textContent = '';
  }

  function showResult(result) {
    const subN = toSubscript(result.order);
    document.querySelector('#approx-label').innerHTML = `Aproximación <code>T${subN}(x)</code>`;
    document.querySelector('#approximation').textContent = formatNumber(result.approximation);
    document.querySelector('#exact-value').textContent = formatNumber(result.exact_value);
    document.querySelector('#absolute-error').textContent = formatNumber(result.absolute_error);
    document.querySelector('#relative-error').textContent = formatPercent(result.relative_error_percent);
    document.querySelector('#truncation-bound').textContent = formatNumber(result.truncation_error_bound);
    resultValues.hidden = false;

    polyExpression.textContent = buildTaylorPolynomial(result.center, result.coefficients);
    polyContainer.hidden = false;

    const rows = result.terms.map((term) => {
      const row = document.createElement('tr');
      const head = document.createElement('th');
      head.scope = 'row';
      head.textContent = term.order;
      row.append(head);

      const values = [
        formatNumber(term.derivative),
        formatNumber(term.coefficient),
        formatNumber(term.term_value),
        formatNumber(term.partial_sum),
        formatNumber(term.absolute_error),
        term.approximate_error === null ? '—' : formatNumber(term.approximate_error),
      ];

      values.forEach((text, index) => {
        const cell = row.insertCell();
        cell.textContent = text;
        if (index === 3) cell.className = 'cell-accent';
      });
      return row;
    });

    tableRows.replaceChildren(...rows);
    document.querySelector('#history-note').textContent =
      `Desarrollo centrado en x₀ = ${formatNumber(result.center, { compact: true })} evaluado en x = ${formatNumber(result.evaluation_point, { compact: true })}.`;
    history.hidden = false;
  }

  async function runCalculation() {
    clearFeedback();
    updateFormulaHeading();

    const params = currentParameters();
    if (![params.center, params.evaluation_point, params.order, ...Object.values(params.coefficients)].every(Number.isFinite)) {
      error.textContent = 'Completa todos los coeficientes, el centro, el punto y el orden.';
      return;
    }
    if (!Number.isInteger(params.order) || params.order < 0 || params.order > 20) {
      error.textContent = 'El orden n debe ser un número entero entre 0 y 20.';
      return;
    }

    status.textContent = 'Calculando polinomio y cotas de error…';
    status.removeAttribute('data-state');
    chartStatus.textContent = 'Actualizando curvas…';
    calculate.setAttribute('aria-disabled', 'true');
    calculate.textContent = 'Calculando…';

    const controller = new AbortController();
    calculation = controller;

    try {
      const response = await solveTaylor(params, controller.signal);
      if (controller.signal.aborted) return;

      showResult(response);
      chart.draw(response);

      const exactMatch = response.absolute_error === 0;
      status.textContent = exactMatch
        ? `Aproximación exacta alcanzada en orden n = ${response.order}`
        : `Serie calculada hasta orden n = ${response.order}`;
      status.dataset.state = 'success';
      chartStatus.textContent = response.plot.exact_y.some((y) => y === null)
        ? 'Se omitieron puntos fuera del dominio de la función.'
        : '';
    } catch (failure) {
      if (!controller.signal.aborted) {
        status.textContent = 'Corrige los parámetros para calcular la serie.';
        status.dataset.state = 'warning';
        chartStatus.textContent = '';
        error.textContent = failure.message;
      }
    } finally {
      if (calculation === controller) {
        calculation = null;
        calculate.removeAttribute('aria-disabled');
        calculate.textContent = 'Calcular serie';
      }
    }
  }

  function loadExample(selected) {
    family = selected;
    generalFormula.textContent = `f(x) = ${family.formula}`;
    domainNote.hidden = true;
    if (family.domain_start !== null) {
      domainNote.textContent = `Dominio de la función: x > ${family.domain_start}. Para ln(x) alrededor de x₀, la serie converge en (0, 2·x₀].`;
      domainNote.hidden = false;
    } else if (family.id === 'trigonometric' || family.id === 'cosine') {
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
    form.elements.center.value = family.center;
    form.elements.evaluation_point.value = family.evaluation_point;
    form.elements.order.value = family.order;
    updateFormulaHeading();
    runCalculation();
  }

  chart.draw(null);
  let catalog;
  try {
    catalog = await listTaylorFamilies();
  } catch (failure) {
    select.options[0].textContent = 'Familias no disponibles';
    error.textContent = failure.message;
    chartStatus.textContent = 'Recarga la página cuando la API esté disponible.';
    return;
  }

  select.replaceChildren(...catalog.map(({ id, name }) => new Option(name, id)));
  select.value = 'exponential';
  fields.disabled = false;
  example.disabled = false;
  calculate.disabled = false;
  loadExample(catalog.find(({ id }) => id === select.value));

  select.addEventListener('change', () => {
    loadExample(catalog.find(({ id }) => id === select.value));
  });
  example.addEventListener('click', () => loadExample(family));
  form.addEventListener('input', ({ target }) => {
    if (target === select) return;
    error.textContent = '';
    updateFormulaHeading();
  });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!calculation) runCalculation();
  });
}
