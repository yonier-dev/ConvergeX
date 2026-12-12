
import {
  solveLagrange,
} from '../api.js';

import {
  createLagrangePlot,
} from './lagrange-plot.js';

export function initLagrangeInterpolation() {

  const MAX_POINTS = 100;

  const form = document.querySelector('#lagrange-form');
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

  const basisSection = document.querySelector('#basis-section');
  const basisContainer = document.querySelector('#basis-polynomials');

  const plot = createLagrangePlot(
    plotElement,
    plotControls,
    (message) => {
      plotStatus.textContent = message;
    },
  );

  function formatNumber(value) {
    if (Math.abs(value) < 1e-12) return '0';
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
        throw new Error(
          'Todos los puntos deben tener coordenadas numéricas válidas.',
        );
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

  // Construye un polinomio a partir de coeficientes
  // ordenados desde el término independiente.
  function buildPolynomial(coefficients) {
    const terms = [];

    for (let i = 0; i < coefficients.length; i++) {
      const coefficient = coefficients[i];

      if (Math.abs(coefficient) < 1e-12) continue;

      const absoluteCoefficient = Math.abs(coefficient);

      let variable = '';

      if (i === 1) {
        variable = 'x';
      } else if (i > 1) {
        variable = `x^${i}`;
      }

      const value = !variable || Math.abs(absoluteCoefficient - 1) > 1e-12
        ? `${formatNumber(absoluteCoefficient)}${variable}`
        : variable;

      if (terms.length === 0) {
        terms.push(coefficient < 0 ? `−${value}` : value);
      } else {
        terms.push(coefficient < 0 ? ` − ${value}` : ` + ${value}`);
      }
    }

    return terms.length > 0 ? terms.join('') : '0';
  }

  function renderBasisPolynomials(basisPolynomials) {
    basisContainer.replaceChildren();

    basisPolynomials.forEach((coefficients, index) => {
      const item = document.createElement('article');
      item.className = 'basis-item';

      const title = document.createElement('h3');
      title.textContent = `L${index}(x)`;

      const expression = document.createElement('p');
      expression.className = 'expression';
      expression.textContent = buildPolynomial(coefficients);

      item.append(title, expression);
      basisContainer.append(item);
    });

    basisSection.hidden = false;
  }

  function showResults(points, data) {
    const {
      x_values: xValues,
      basis_polynomials: basisPolynomials,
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

    polynomialExpression.textContent =
      `P(x) = ${buildPolynomial(coefficients)}`;

    renderBasisPolynomials(basisPolynomials);

    resultStatus.textContent = 'Interpolación calculada correctamente.';
    plotStatus.textContent = 'Gráfica del polinomio interpolante.';

    plot.draw(
      points,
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
        throw new Error(
          'El punto de evaluación debe ser un número válido.',
        );
      }

      const parameters = {
        points,
        evaluation_point: evaluationPoint,
      };

      calculateButton.disabled = true;
      calculateButton.textContent = 'Calculando...';

      resultStatus.textContent = 'Calculando interpolación...';

      const data = await solveLagrange(parameters);

      showResults(points, data);

    } catch (error) {
      showError(error.message);
      resultStatus.textContent =
        'No se pudo calcular la interpolación.';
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

    resultStatus.textContent =
      'Ejemplo cargado. Calcula para ver los resultados.';

    plotStatus.textContent =
      'Ejemplo cargado. Esperando el cálculo.';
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
