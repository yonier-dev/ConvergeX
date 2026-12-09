
import {
  solveDividedDifferences,
} from '../api.js';

import {
  createInterpolationPlot,
} from './plot.js';

export function initNewtonInterpolation() {

const MAX_POINTS = 100;

const form = document.querySelector('#newton-form');
const pointsContainer = document.querySelector('#points-container');
const addPointButton = document.querySelector('#add-point');
const exampleButton = document.querySelector('#example');
const evaluationInput = document.querySelector('#evaluation-point');
const calculateButton = document.querySelector('#calculate');
const formError = document.querySelector('#form-error');

const plotElement = document.querySelector('#interpolation-plot');
const plotControls = document.querySelector('#plot-controls');
const plotStatus = document.querySelector('#plot-status');

const resultStatus = document.querySelector('#result-status');
const resultValues = document.querySelector('#result-values');
const polynomialDegree = document.querySelector('#polynomial-degree');
const pointCount = document.querySelector('#point-count');
const evaluationResult = document.querySelector('#evaluation-result');

const polynomialContainer = document.querySelector('#polynomial-container');
const polynomialExpression = document.querySelector('#polynomial-expression');

const history = document.querySelector('#history');
const differenceHeaders = document.querySelector('#difference-headers');
const differenceRows = document.querySelector('#difference-rows');

const plot = createInterpolationPlot(
  plotElement,
  plotControls,
  (message) => {
    plotStatus.textContent = message;
  },
);

function formatNumber(value) {
  return Number(value.toPrecision(8)).toString();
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
      showError('Se necesitan al menos dos puntos.');
      return;
    }

    row.remove();
    updatePointControls();
  });

  row.append(xLabel, yLabel, removeButton);
  pointsContainer.append(row);

  updatePointControls();
}

function updatePointControls() {
  const count = pointsContainer.children.length;

  addPointButton.disabled = count >= MAX_POINTS;

  for (const row of pointsContainer.children) {
    const removeButton = row.querySelector('.remove-point');
    removeButton.disabled = count <= 2;
  }
}

function loadPoints(points) {
  pointsContainer.replaceChildren();

  for (const point of points) {
    createPointRow(point.x, point.y);
  }

  updatePointControls();
}

function collectPoints() {
  const points = [];

  for (const row of pointsContainer.children) {
    const inputs = row.querySelectorAll('input');
    const x = inputs[0].valueAsNumber;
    const y = inputs[1].valueAsNumber;

    if (!Number.isFinite(x) || !Number.isFinite(y)) {
      throw new Error('Todos los puntos deben tener coordenadas numéricas válidas.');
    }

    points.push({ x, y });
  }

  if (points.length < 2) {
    throw new Error('Debes ingresar al menos dos puntos.');
  }

  if (points.length > MAX_POINTS) {
    throw new Error(`No puedes ingresar más de ${MAX_POINTS} puntos.`);
  }

  const xValues = points.map((point) => point.x);

  if (new Set(xValues).size !== xValues.length) {
    throw new Error('Las coordenadas x no pueden repetirse.');
  }

  return points;
}

function showError(message) {
  formError.textContent = message;
}

function clearError() {
  formError.textContent = '';
}

function buildPolynomial(xValues, coefficients) {
  let expression = `P(x) = ${formatNumber(coefficients[0])}`;

  for (let i = 1; i < coefficients.length; i++) {
    const coefficient = coefficients[i];

    if (coefficient === 0) continue;

    const sign = coefficient < 0 ? ' − ' : ' + ';
    const absoluteCoefficient = Math.abs(coefficient);

    let term = `${sign}${formatNumber(absoluteCoefficient)}`;

    for (let j = 0; j < i; j++) {
      const value = xValues[j];
      const factor = value < 0
        ? `(x + ${formatNumber(Math.abs(value))})`
        : `(x − ${formatNumber(value)})`;

      term += factor;
    }

    expression += term;
  }

  return expression;
}

function renderTable(table, xValues) {
  differenceHeaders.replaceChildren();
  differenceRows.replaceChildren();

  const headerRow = document.createElement('tr');

  const headers = ['xᵢ', 'f[xᵢ]'];

  for (let i = 1; i < xValues.length; i++) {
    headers.push(`Orden ${i}`);
  }

  for (const label of headers) {
    const th = document.createElement('th');
    th.scope = 'col';
    th.textContent = label;
    headerRow.append(th);
  }

  differenceHeaders.append(headerRow);

  for (let i = 0; i < table.length; i++) {
    const row = document.createElement('tr');

    const xCell = document.createElement('td');
    xCell.textContent = formatNumber(xValues[i]);
    row.append(xCell);

    for (let j = 0; j < table.length; j++) {
      const cell = document.createElement('td');
      const value = table[i][j];

      cell.textContent = value === null || value === undefined
        ? '—'
        : formatNumber(value);

      row.append(cell);
    }

    differenceRows.append(row);
  }

  history.hidden = false;
}

function showResults(points, data) {
  const {
    x_values: xValues,
    table,
    coefficients,
    evaluation_point: evaluationPoint,
    evaluation_result: evaluation,
  } = data;

  resultValues.hidden = false;
  polynomialContainer.hidden = false;

  polynomialDegree.textContent = String(coefficients.length - 1);
  pointCount.textContent = String(points.length);

  evaluationResult.textContent = evaluation === null
    ? 'No solicitada'
    : formatNumber(evaluation);

  polynomialExpression.textContent = buildPolynomial(
    xValues,
    coefficients,
  );

  renderTable(table, xValues);

  resultStatus.textContent = 'Interpolación calculada correctamente.';
  plotStatus.textContent = 'Gráfica del polinomio interpolante.';

  plot.draw(
    points,
    xValues,
    coefficients,
    evaluationPoint,
    evaluation,
  );
}

async function calculateInterpolation() {
  clearError();

  try {
    const points = collectPoints();

    const evaluationPoint = evaluationInput.value.trim() === ''
      ? null
      : evaluationInput.valueAsNumber;

    if (
      evaluationPoint !== null &&
      !Number.isFinite(evaluationPoint)
    ) {
      throw new Error('El punto de evaluación debe ser un número válido.');
    }

    const parameters = {
      points,
      evaluation_point: evaluationPoint,
    };

    calculateButton.disabled = true;
    calculateButton.textContent = 'Calculando...';

    resultStatus.textContent = 'Calculando interpolación...';

    const data = await solveDividedDifferences(parameters);

    showResults(points, data);
  } catch (error) {
    showError(error.message);
    resultStatus.textContent = 'No se pudo calcular la interpolación.';
  } finally {
    calculateButton.disabled = false;
    calculateButton.textContent = 'Calcular interpolación';
  }
}

addPointButton.addEventListener('click', () => {
  if (pointsContainer.children.length >= MAX_POINTS) return;

  createPointRow();
  clearError();
});

exampleButton.addEventListener('click', () => {
  loadPoints([
    { x: 1, y: 2 },
    { x: 2, y: 3 },
    { x: 3, y: 6 },
  ]);

  evaluationInput.value = '2.5';
  clearError();

  resultStatus.textContent = 'Ejemplo cargado. Calcula para ver los resultados.';
  plotStatus.textContent = 'Ejemplo cargado. Esperando el cálculo.';
});

form.addEventListener('submit', (event) => {
  event.preventDefault();
  calculateInterpolation();
});

// Iniciar con dos filas vacías.
loadPoints([
  { x: '', y: '' },
  { x: '', y: '' },
]);

}
