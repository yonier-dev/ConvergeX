
import Plotly from 'plotly.js-basic-dist-min';

export function createLagrangePlot(element, controls, onError) {
  const css = getComputedStyle(document.documentElement);
  const color = (name) => css.getPropertyValue(`--${name}`).trim();

  const axes = {
    color: color('text-subtle'),
    gridcolor: color('plot-grid'),
    zerolinecolor: color('axis-zero'),
    zerolinewidth: 1.5,
    tickfont: { size: 11 },
    automargin: true,
  };

  const config = {
    responsive: true,
    displayModeBar: false,
    displaylogo: false,
  };

  let mode = 'zoom';
  let queue = Promise.resolve();
  let renderId = 0;

  // Evalúa un polinomio cuyos coeficientes están
  // organizados desde el término independiente.
  function evaluatePolynomial(x, coefficients) {
    let result = 0;

    for (let i = coefficients.length - 1; i >= 0; i--) {
      result = result * x + coefficients[i];
    }

    return result;
  }

  function draw(points, coefficients, evaluationPoint, evaluationResult) {
    const id = ++renderId;

    if (points.length < 2 || coefficients.length === 0) return;

    const allX = points.map((point) => point.x);

    if (evaluationPoint !== null && Number.isFinite(evaluationPoint)) {
      allX.push(evaluationPoint);
    }

    const min = Math.min(...allX);
    const max = Math.max(...allX);
    const padding = (max - min) * 0.15 || 1;

    const lower = min - padding;
    const upper = max + padding;
    const sampleCount = 250;

    const x = Array.from(
      { length: sampleCount },
      (_, i) => lower + (upper - lower) * i / (sampleCount - 1),
    );

    const y = x.map((value) =>
      evaluatePolynomial(value, coefficients),
    );

    const traces = [
      {
        type: 'scatter',
        mode: 'lines',
        x,
        y,
        name: 'Polinomio interpolador',
        line: { color: color('cyan'), width: 2.5 },
        hovertemplate: 'x = %{x:.8g}<br>P(x) = %{y:.8g}<extra></extra>',
      },
      {
        type: 'scatter',
        mode: 'markers',
        x: points.map((point) => point.x),
        y: points.map((point) => point.y),
        name: 'Puntos originales',
        marker: {
          color: color('violet'),
          size: 10,
          symbol: 'circle',
          line: { color: color('heading'), width: 1 },
        },
        hovertemplate: 'Punto<br>x = %{x:.8g}<br>y = %{y:.8g}<extra></extra>',
      },
    ];

    if (
      evaluationPoint !== null &&
      Number.isFinite(evaluationPoint) &&
      evaluationResult !== null
    ) {
      traces.push({
        type: 'scatter',
        mode: 'markers',
        x: [evaluationPoint],
        y: [evaluationResult],
        name: 'Evaluación',
        marker: {
          color: color('success'),
          size: 13,
          symbol: 'diamond',
        },
        hovertemplate: 'Evaluación<br>x = %{x:.8g}<br>P(x) = %{y:.8g}<extra></extra>',
      });
    }

    queue = queue.then(async () => {
      if (id !== renderId) return;

      await Plotly.react(element, traces, {
        autosize: true,
        paper_bgcolor: color('plot-background'),
        plot_bgcolor: color('plot-background'),
        font: {
          family: 'system-ui, sans-serif',
          color: color('text'),
        },
        margin: { l: 56, r: 20, t: 14, b: 45 },
        xaxis: { ...axes, title: { text: 'x' } },
        yaxis: { ...axes, title: { text: 'P(x)' } },
        showlegend: false,
        dragmode: mode,
        hovermode: 'closest',
      }, config);
    }).catch(() => {
      if (id === renderId) {
        onError('No se pudo dibujar la gráfica de Lagrange.');
      }
    });
  }

  controls.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;

    if (button.dataset.mode) {
      mode = button.dataset.mode;

      for (const item of controls.querySelectorAll('[data-mode]')) {
        item.setAttribute('aria-pressed', String(item === button));
      }
    }

    const update = button.hasAttribute('data-reset')
      ? { 'xaxis.autorange': true, 'yaxis.autorange': true }
      : { dragmode: mode };

    queue = queue
      .then(() => Plotly.relayout(element, update))
      .catch(() => {});
  });

  return { draw };
}
