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

const STARTUP_BUDGET_MS = 90_000;
const CATALOG_ATTEMPT_MS = 10_000;
const RETRY_PAUSE_MS = 2000;
const startupStatuses = new Set([502, 503, 504]);

function pause(signal) {
  return new Promise((resolve) => {
    const finish = () => {
      clearTimeout(timer);
      signal.removeEventListener('abort', finish);
      resolve();
    };
    const timer = setTimeout(finish, RETRY_PAUSE_MS);
    signal.addEventListener('abort', finish, { once: true });
    if (signal.aborted) finish();
  });
}

async function request(path, parameters, signal) {
  const isCatalog = !parameters;
  const budget = AbortSignal.timeout(STARTUP_BUDGET_MS);
  const deadline = signal ? AbortSignal.any([budget, signal]) : budget;
  let response;
  let data;

  while (!deadline.aborted) {
    const attempt = isCatalog
      ? AbortSignal.any([deadline, AbortSignal.timeout(CATALOG_ATTEMPT_MS)])
      : deadline;
    try {
      response = await fetch(path, {
        method: isCatalog ? 'GET' : 'POST',
        ...(parameters && {
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(parameters),
        }),
        signal: attempt,
      });
      // El proxy puede responder con una página HTML mientras despierta el servicio.
      const loadingPage = response.ok && response.headers.get('content-type')?.includes('text/html');
      if (!startupStatuses.has(response.status) && !loadingPage) {
        data = await response.json();
        break;
      }
    } catch {
      signal?.throwIfAborted();
      // Si ya hay una respuesta definitiva, un JSON inválido no merece un reintento.
      if (response && !attempt.aborted) break;
    }

    if (!isCatalog) break;
    response = undefined;
    await pause(deadline);
  }

  signal?.throwIfAborted();
  if (response?.ok && data) return data;
  if (!response || deadline.aborted || startupStatuses.has(response.status) ||
      response.headers.get('content-type')?.includes('text/html')) {
    throw new Error(isCatalog
      ? 'El servicio no respondió. Si acaba de iniciarse, espera un momento y recarga la página.'
      : 'El servicio no completó el cálculo. Espera un momento y vuelve a intentarlo.');
  }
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
