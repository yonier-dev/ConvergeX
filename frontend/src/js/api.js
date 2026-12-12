const fieldLabels = {
  family: 'Familia',
  coefficients: 'Coeficientes',
  lower_bound: 'Extremo inferior',
  upper_bound: 'Extremo superior',
  tolerance: 'Tolerancia',
  max_iterations: 'Máximo de iteraciones',
  x0: 'Valor inicial x₀',
  x1: 'Valor inicial x₁',
  center: 'Centro x₀',
  order: 'Orden n',
  model: 'Modelo',
  points: 'Puntos',
  evaluation_point: 'Punto de evaluación',
};

function formatFieldLocation(loc) {
  const label = fieldLabels[loc[1]];
  if (loc[1] === 'points' && typeof loc[2] === 'number') {
    const axis = loc[3] ? `, ${loc[3]}` : '';
    return `Punto ${loc[2] + 1}${axis}`;
  }
  return label;
}

async function request(path, parameters, signal) {
  const timeout = AbortSignal.timeout(10000);
  let response;
  try {
    response = await fetch(path, {
      method: parameters ? 'POST' : 'GET',
      ...(parameters && {
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(parameters),
      }),
      signal: signal ? AbortSignal.any([timeout, signal]) : timeout,
    });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new Error('La API no respondió. Comprueba que el backend esté en ejecución.');
  }

  const data = await response.json().catch(() => null);
  if (response.ok && data) return data;
  if (typeof data?.detail === 'string') throw new Error(data.detail);
  if (Array.isArray(data?.detail)) {
    const messages = data.detail.map(({ loc, msg }) => {
      const label = formatFieldLocation(loc);
      return label ? `${label}: ${msg}` : msg;
    });
    throw new Error(messages.join(' '));
  }
  throw new Error('La API no pudo completar la solicitud. Comprueba el backend e inténtalo de nuevo.');
}

export const listFamilies = () => request('/api/functions');
export const sampleFunction = (parameters, signal) => request('/api/functions/sample', parameters, signal);
export const solveBisection = (parameters, signal) => request('/api/methods/bisection', parameters, signal);
export const solveNewtonRaphson = (parameters, signal) =>
  request('/api/methods/newton-raphson', parameters, signal);
export const solveSecant = (parameters, signal) => request('/api/methods/secant', parameters, signal);
export const solveDividedDifferences = (parameters, signal) =>
  request('/api/interpolation/divided-differences', parameters, signal);
export const listTaylorFamilies = () => request('/api/methods/taylor/functions');
export const solveTaylor = (parameters, signal) => request('/api/methods/taylor', parameters, signal);
export const solveCurveFitting = (parameters, signal) =>
  request('/api/methods/curve-fitting', parameters, signal);


export const solveLagrange = (parameters, signal) =>
  request('/api/interpolation/lagrange', parameters, signal);

export const calculateError = (parameters, signal) =>
  request('/api/errors/calculate', parameters, signal);
