import { solveNewtonRaphson } from '../api.js';
import { initialMarkers, initOpenMethod, iterateTraces } from './open-method-page.js';

// Valores iniciales de ejemplo. Todos convergen y dejan ver varias tangentes en la gráfica.
// Con la trigonométrica, x₀ = 1.5 salta a otra raíz lejana; por eso se usa x₀ = 1.
const EXAMPLE_STARTS = { quadratic: 3, cubic: 2, exponential: 2, logarithmic: 4, trigonometric: 1 };

// Tangente en (xₙ, f(xₙ)) hasta su corte con el eje x en xₙ₊₁.
function overlay(result, color, initial) {
  const start = initialMarkers(initial, color);
  if (!result) return [start];
  const steps = result.history;
  return [{
    type: 'scatter', mode: 'lines', hoverinfo: 'skip',
    x: steps.flatMap((step) => [step.x, step.next_x, null]),
    y: steps.flatMap((step) => [step.function_value, 0, null]),
    line: { color: color('violet'), width: 1.6 },
  }, ...iterateTraces(steps.map((step) => [step.x, step.function_value]), color), start];
}

export function initNewtonRaphson() {
  return initOpenMethod({
    solve: solveNewtonRaphson,
    initialFields: ['x0'],
    defaults: (family) => ({
      x0: EXAMPLE_STARTS[family.id] ?? (family.lower_bound + family.upper_bound) / 2,
    }),
    zeroSlopeMessage: 'Sin convergencia · la derivada se anuló y la tangente quedó horizontal',
    columns: (step) => [step.x, step.function_value, step.derivative_value, step.next_x, step.estimated_error],
    accentColumn: 3,
    iterates: (result) => result.history.map((step) => step.x),
    overlay,
  });
}
