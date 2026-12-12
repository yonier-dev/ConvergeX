import { solveCurveFitting } from '../api.js';
import { formatNumber } from '../format.js';
import { createCurveFittingPlot } from './curve-fitting-plot.js';

const MAX_POINTS = 100;

const MODEL_META = {
  linear: {
    formula: 'ŷ(x) = a·x + b',
    note: 'Minimiza directamente Sᵣ = Σ(yᵢ − (a·xᵢ + b))² mediante ecuaciones normales.',
    paramALabel: 'Pendiente <code>a</code>',
    paramBLabel: 'Intercepto <code>b</code>',
    evaluation: '7',
    points: [
      { x: 1, y: 2.3 },
      { x: 2, y: 4.1 },
      { x: 3, y: 6.2 },
      { x: 4, y: 8.0 },
      { x: 5, y: 10.4 },
      { x: 6, y: 12.1 },
    ],
  },
  exponential: {
    formula: 'ŷ(x) = a·e^(b·x)',
    note: 'Linealización: ln(y) = ln(a) + b·x. Requiere observaciones con y > 0.',
    paramALabel: 'Coeficiente <code>a</code>',
    paramBLabel: 'Tasa <code>b</code>',
    evaluation: '3.5',
    points: [
      { x: 0, y: 1.5 },
      { x: 1, y: 2.5 },
      { x: 2, y: 4.1 },
      { x: 3, y: 6.7 },
      { x: 4, y: 11.1 },
      { x: 5, y: 18.3 },
    ],
  },
};

function formatLinearEquation(slope, intercept, lhs = 'ŷ(x)') {
  const sign = intercept < 0 ? ' − ' : ' + ';
  return `${lhs} = ${formatNumber(slope, { compact: true })}·x${sign}${formatNumber(Math.abs(intercept), { compact: true })}`;
}

function formatExponentialEquation(paramA, paramB) {
  const expPart = paramB < 0
    ? `(−${formatNumber(Math.abs(paramB), { compact: true })}·x)`
    : `(${formatNumber(paramB, { compact: true })}·x)`;
  return `ŷ(x) = ${formatNumber(paramA, { compact: true })}·e^${expPart}`;
}

export function initCurveFitting() {
  const form = document.querySelector('#fitting-form');
  const modelSelect = document.querySelector('#model');
  const generalFormula = document.querySelector('#general-formula');
  const domainNote = document.querySelector('#domain-note');
  const pointsContainer = document.querySelector('#points-container');
  const addPointButton = document.querySelector('#add-point');
  const exampleButton = document.querySelector('#example');
  const evaluationInput = document.querySelector('#evaluation-point');
  const calculateButton = document.querySelector('#calculate');
  const formError = document.querySelector('#form-error');

  const currentEquation = document.querySelector('#current-equation');
  const plotStatus = document.querySelector('#plot-status');

  const resultStatus = document.querySelector('#result-status');
  const resultValues = document.querySelector('#result-values');
  const rSquaredEl = document.querySelector('#r-squared');
  const paramALabel = document.querySelector('#param-a-label');
  const paramBLabel = document.querySelector('#param-b-label');
  const paramAEl = document.querySelector('#param-a');
  const paramBEl = document.querySelector('#param-b');
  const standardErrorEl = document.querySelector('#standard-error');
  const evaluationResultEl = document.querySelector('#evaluation-result');

  const equationContainer = document.querySelector('#equation-container');
  const fittedEquation = document.querySelector('#fitted-equation');
  const linearizedEquation = document.querySelector('#linearized-equation');
  const sumsSummary = document.querySelector('#sums-summary');

  const history = document.querySelector('#history');
  const fittingHeaders = document.querySelector('#fitting-headers');
  const fittingRows = document.querySelector('#fitting-rows');
  const fittingFoot = document.querySelector('#fitting-foot');

  const plot = createCurveFittingPlot(
    document.querySelector('#fitting-plot'),
    document.querySelector('#plot-controls'),
    document.querySelector('#legend-evaluation'),
    (message) => { plotStatus.textContent = message; },
  );

  let calculation = null;
  let usingDefaultExample = true;

  function updateModelInfo() {
    const meta = MODEL_META[modelSelect.value];
    generalFormula.textContent = meta.formula;
    domainNote.textContent = meta.note;
    domainNote.hidden = false;
    paramALabel.innerHTML = meta.paramALabel;
    paramBLabel.innerHTML = meta.paramBLabel;
  }

  function updatePointControls() {
    const count = pointsContainer.children.length;
    addPointButton.disabled = count >= MAX_POINTS;
    for (const row of pointsContainer.children) {
      row.querySelector('.remove-point').disabled = count <= 2;
    }
  }

  function createPointRow(x = '', y = '') {
    const row = document.createElement('div');
    row.className = 'point-row';

    const xLabel = document.createElement('label');
    xLabel.textContent = 'x';
    const xInput = document.createElement('input');
    xInput.type = 'number';
    xInput.step = 'any';
    xInput.required = true;
    xInput.value = x;
    xInput.setAttribute('aria-label', 'Coordenada x');
    xLabel.append(xInput);

    const yLabel = document.createElement('label');
    yLabel.textContent = 'y';
    const yInput = document.createElement('input');
    yInput.type = 'number';
    yInput.step = 'any';
    yInput.required = true;
    yInput.value = y;
    yInput.setAttribute('aria-label', 'Coordenada y');
    yLabel.append(yInput);

    const removeButton = document.createElement('button');
    removeButton.type = 'button';
    removeButton.className = 'remove-point';
    removeButton.textContent = '×';
    removeButton.setAttribute('aria-label', 'Eliminar punto');

    removeButton.addEventListener('click', () => {
      if (pointsContainer.children.length <= 2) {
        formError.textContent = 'Se necesitan al menos dos puntos para ajustar una curva.';
        return;
      }
      usingDefaultExample = false;
      row.remove();
      updatePointControls();
      formError.textContent = '';
    });

    row.append(xLabel, yLabel, removeButton);
    pointsContainer.append(row);
    updatePointControls();
  }

  function loadPoints(points) {
    pointsContainer.replaceChildren();
    for (const point of points) {
      createPointRow(point.x, point.y);
    }
    updatePointControls();
  }

  function collectPoints() {
    const model = modelSelect.value;
    const points = [];

    for (const row of pointsContainer.children) {
      const inputs = row.querySelectorAll('input');
      const x = inputs[0].valueAsNumber;
      const y = inputs[1].valueAsNumber;
      if (!Number.isFinite(x) || !Number.isFinite(y)) {
        throw new Error('Completa todas las coordenadas (x, y) con números válidos.');
      }
      if (model === 'exponential' && y <= 0) {
        throw new Error('El modelo exponencial linealizado requiere que todos los valores de y sean mayores que cero.');
      }
      points.push({ x, y });
    }

    if (points.length < 2) {
      throw new Error('Ingresa al menos dos puntos.');
    }
    if (new Set(points.map((p) => p.x)).size < 2) {
      throw new Error('Los puntos deben tener al menos dos coordenadas x distintas.');
    }
    return points;
  }

  function renderSummaries(sums, result) {
    const items = [
      ['n', String(sums.count)],
      ['Σxᵢ', formatNumber(sums.sum_x)],
      ['Σyᵢ', formatNumber(sums.sum_y)],
      ['Σxᵢ²', formatNumber(sums.sum_xx)],
    ];
    if (result.model === 'exponential') {
      items.push(
        ['Σln(yᵢ)', formatNumber(sums.sum_ln_y)],
        ['Σxᵢ·ln(yᵢ)', formatNumber(sums.sum_x_ln_y)],
      );
    } else {
      items.push(['Σxᵢ·yᵢ', formatNumber(sums.sum_xy)]);
    }
    items.push(
      ['x̄', formatNumber(sums.mean_x, { compact: true })],
      ['ȳ', formatNumber(sums.mean_y, { compact: true })],
      ['Correlación r', formatNumber(result.correlation, { compact: true })],
      ['RMSE', formatNumber(result.rmse, { compact: true })],
    );

    const elements = items.map(([label, val]) => {
      const span = document.createElement('span');
      const strong = document.createElement('strong');
      strong.textContent = `${label}: `;
      span.append(strong, val);
      return span;
    });
    sumsSummary.replaceChildren(...elements);
  }

  function renderTable(result) {
    const isExp = result.model === 'exponential';
    const headerLabels = isExp
      ? ['#', 'xᵢ', 'yᵢ', 'ln(yᵢ)', 'Ajustado ŷᵢ', 'Residuo eᵢ', 'Error eᵢ²']
      : ['#', 'xᵢ', 'yᵢ', 'Ajustado ŷᵢ', 'Residuo eᵢ', 'Error eᵢ²'];

    const headerRow = document.createElement('tr');
    for (const label of headerLabels) {
      const th = document.createElement('th');
      th.scope = 'col';
      th.textContent = label;
      headerRow.append(th);
    }
    fittingHeaders.replaceChildren(headerRow);

    const rows = result.points.map((pt) => {
      const row = document.createElement('tr');
      const th = document.createElement('th');
      th.scope = 'row';
      th.textContent = pt.index;
      row.append(th);

      const cols = isExp
        ? [pt.x, pt.y, pt.transformed_y, pt.predicted_y, pt.residual, pt.squared_error]
        : [pt.x, pt.y, pt.predicted_y, pt.residual, pt.squared_error];
      const accentIdx = isExp ? 3 : 2;

      cols.forEach((val, idx) => {
        const cell = row.insertCell();
        cell.textContent = formatNumber(val);
        if (idx === accentIdx) cell.className = 'cell-accent';
      });
      return row;
    });
    fittingRows.replaceChildren(...rows);

    const footRow = document.createElement('tr');
    const footHead = document.createElement('th');
    footHead.scope = 'row';
    footHead.textContent = 'Σ';
    footRow.append(footHead);

    const footValues = isExp
      ? [
        formatNumber(result.sums.sum_x),
        formatNumber(result.sums.sum_y),
        formatNumber(result.sums.sum_ln_y),
        '—',
        '—',
        formatNumber(result.sse),
      ]
      : [
        formatNumber(result.sums.sum_x),
        formatNumber(result.sums.sum_y),
        '—',
        '—',
        formatNumber(result.sse),
      ];

    for (const text of footValues) {
      const cell = footRow.insertCell();
      cell.textContent = text;
    }
    fittingFoot.replaceChildren(footRow);
    history.hidden = false;
  }

  function showResults(result) {
    const eq = result.model === 'linear'
      ? formatLinearEquation(result.parameter_a, result.parameter_b)
      : formatExponentialEquation(result.parameter_a, result.parameter_b);

    currentEquation.textContent = eq;
    fittedEquation.textContent = eq;

    if (result.model === 'exponential') {
      const linEq = formatLinearEquation(result.parameter_b, result.linearized_intercept, 'ln(ŷ)');
      linearizedEquation.textContent =
        `Sistema linealizado: ${linEq} · R² linealizado = ${formatNumber(result.linearized_r_squared)}`;
      linearizedEquation.hidden = false;
    } else {
      linearizedEquation.hidden = true;
    }

    rSquaredEl.textContent = formatNumber(result.r_squared);
    paramAEl.textContent = formatNumber(result.parameter_a);
    paramBEl.textContent = formatNumber(result.parameter_b);
    standardErrorEl.textContent = result.sums.count <= 2
      ? '0 (ajuste exacto)'
      : formatNumber(result.standard_error);
    evaluationResultEl.textContent = result.evaluation_result === null
      ? 'No solicitada'
      : formatNumber(result.evaluation_result);

    resultValues.hidden = false;
    equationContainer.hidden = false;
    renderSummaries(result.sums, result);
    renderTable(result);
    plot.draw(result);
  }

  async function runFitting() {
    calculation?.abort();
    calculation = null;
    formError.textContent = '';

    let points;
    let evaluationPoint = null;
    try {
      points = collectPoints();
      if (evaluationInput.value.trim() !== '') {
        evaluationPoint = evaluationInput.valueAsNumber;
        if (!Number.isFinite(evaluationPoint)) {
          throw new Error('El punto de evaluación debe ser un número finito.');
        }
      }
    } catch (validationError) {
      formError.textContent = validationError.message;
      resultStatus.textContent = 'Corrige los datos de entrada para ajustar el modelo.';
      resultStatus.dataset.state = 'warning';
      plotStatus.textContent = '';
      return;
    }

    const controller = new AbortController();
    calculation = controller;
    calculateButton.setAttribute('aria-disabled', 'true');
    calculateButton.textContent = 'Ajustando…';
    resultStatus.textContent = 'Resolviendo ecuaciones normales…';
    resultStatus.removeAttribute('data-state');
    plotStatus.textContent = 'Actualizando gráfica de dispersión…';

    try {
      const response = await solveCurveFitting(
        {
          model: modelSelect.value,
          points,
          evaluation_point: evaluationPoint,
        },
        controller.signal,
      );
      if (controller.signal.aborted) return;

      showResults(response);
      resultStatus.textContent =
        `Modelo ajustado con ${response.sums.count} puntos · Sᵣ = ${formatNumber(response.sse, { compact: true })}`;
      resultStatus.dataset.state = 'success';
      plotStatus.textContent = '';
    } catch (failure) {
      if (!controller.signal.aborted) {
        formError.textContent = failure.message;
        resultStatus.textContent = 'No se pudo completar el ajuste de curvas.';
        resultStatus.dataset.state = 'warning';
        plotStatus.textContent = '';
      }
    } finally {
      if (calculation === controller) {
        calculation = null;
        calculateButton.removeAttribute('aria-disabled');
        calculateButton.textContent = 'Ajustar curva';
      }
    }
  }

  function loadModelExample(modelId) {
    const meta = MODEL_META[modelId];
    usingDefaultExample = true;
    updateModelInfo();
    loadPoints(meta.points);
    evaluationInput.value = meta.evaluation;
    formError.textContent = '';
    runFitting();
  }

  addPointButton.addEventListener('click', () => {
    if (pointsContainer.children.length >= MAX_POINTS) return;
    usingDefaultExample = false;
    createPointRow();
    formError.textContent = '';
  });

  exampleButton.addEventListener('click', () => {
    loadModelExample(modelSelect.value);
  });

  modelSelect.addEventListener('change', () => {
    updateModelInfo();
    if (usingDefaultExample) {
      loadModelExample(modelSelect.value);
    } else {
      runFitting();
    }
  });

  pointsContainer.addEventListener('input', () => {
    usingDefaultExample = false;
    formError.textContent = '';
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!calculation) runFitting();
  });

  plot.draw(null);
  loadModelExample(modelSelect.value);
}
