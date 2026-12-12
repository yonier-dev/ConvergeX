import { calculateError } from './api.js';
import { formatNumber } from './format.js';

const form = document.querySelector('#error-form');
const fields = form.elements;
const labels = [document.querySelector('#first-label'), document.querySelector('#second-label')];
const bracket = document.querySelector('#bracket');
const status = document.querySelector('#form-error');
const output = document.querySelector('#error-output');
let calculation;

function clearResult() {
  calculation?.abort();
  output.hidden = true;
  status.textContent = '';
}

function updateFields() {
  const kind = fields.kind.value;
  const bound = kind === 'bound';
  const names = bound ? ['Extremo inferior a', 'Extremo superior b']
    : kind.startsWith('approx') ? ['Iteración anterior xₖ₋₁', 'Iteración actual xₖ']
      : ['Valor verdadero', 'Aproximación'];
  labels.forEach((label, index) => { label.textContent = names[index]; });
  bracket.hidden = !bound;
  fields.bracket_confirmed.checked = false;
  fields.first.value = '';
  fields.second.value = '';
}

form.addEventListener('input', clearResult);
fields.kind.addEventListener('change', updateFields);

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  clearResult();
  const controller = new AbortController();
  calculation = controller;
  const { value: kind } = fields.kind;
  try {
    const result = await calculateError({
      kind,
      first: fields.first.valueAsNumber,
      second: fields.second.valueAsNumber,
      bracket_confirmed: fields.bracket_confirmed.checked,
    }, controller.signal);
    if (controller.signal.aborted) return;
    document.querySelector('#formula').textContent = result.formula;
    document.querySelector('#substitution').textContent = result.substitution;
    document.querySelector('#error-result').textContent =
      formatNumber(result.result) + (kind === 'percentage' ? ' %' : '');
    document.querySelector('#error-result-label').textContent = kind === 'bound' ? 'Cota superior' : 'Resultado';
    output.hidden = false;
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = error.message;
  }
});
