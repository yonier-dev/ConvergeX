import { solveSecant } from '../api.js';
import { initialMarkers, initOpenMethod, iterateTraces } from './open-method-page.js';

// Recta que pasa por (xₙ₋₁, f(xₙ₋₁)) y (xₙ, f(xₙ)), prolongada hasta el eje x en xₙ₊₁.
function overlay(result, color, initial) {
  const start = initialMarkers(initial, color);
  if (!result) return [start];
  const steps = result.history;
  const segments = steps.map((step) => [
    [step.previous_x, step.previous_function_value],
    [step.x, step.function_value],
    [step.next_x, 0],
  ].sort((first, second) => first[0] - second[0]));
  const points = steps.length
    ? [[steps[0].previous_x, steps[0].previous_function_value], ...steps.map((step) => [step.x, step.function_value])]
    : [];
  return [{
    type: 'scatter', mode: 'lines', hoverinfo: 'skip',
    x: segments.flatMap((segment) => [segment[0][0], segment[2][0], null]),
    y: segments.flatMap((segment) => [segment[0][1], segment[2][1], null]),
    line: { color: color('violet'), width: 1.6 },
  }, ...iterateTraces(points, color), start];
}

export function initSecant() {
  return initOpenMethod({
    solve: solveSecant,
    initialFields: ['x0', 'x1'],
    defaults: (family) => ({ x0: family.lower_bound, x1: family.upper_bound }),
    zeroSlopeMessage: 'Sin convergencia · f(xₙ) = f(xₙ₋₁) y la secante quedó horizontal',
    columns: (step) => [
      step.previous_x, step.x, step.previous_function_value, step.function_value,
      step.next_x, step.estimated_error,
    ],
    accentColumn: 4,
    iterates: (result) => result.history.flatMap((step) => [step.previous_x, step.x]),
    overlay,
  });
}
