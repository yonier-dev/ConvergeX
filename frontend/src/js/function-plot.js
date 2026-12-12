import Plotly from 'plotly.js-basic-dist-min';

// options.showInterval: sombrea [lower_bound, upper_bound] y marca sus extremos (bisección).
// options.overlay(result, color): devuelve trazas extra, por ejemplo tangentes o secantes.
export function createFunctionPlot(element, controls, rootLegend, onError, options = {}) {
  const { showInterval = true, overlay = null } = options;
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
  const config = { responsive: true, displayModeBar: false, displaylogo: false };
  let mode = 'zoom';
  let queue = Promise.resolve();
  let previousSample;
  let revision = 0;
  let renderId = 0;

  function draw(sample, result) {
    const traces = [];
    const shapes = [];
    if (sample) {
      const { lower_bound: lower, upper_bound: upper } = sample.parameters;
      const { x, y, endpoint_values: endpoints } = sample.points;
      traces.push({
        type: 'scatter', mode: 'lines', x, y, connectgaps: false,
        line: { color: color('cyan'), width: 2.5 },
        hovertemplate: 'x = %{x:.8g}<br>f(x) = %{y:.8g}<extra></extra>',
      });
      if (showInterval) {
        shapes.push({
          type: 'rect', xref: 'x', yref: 'paper',
          x0: lower, x1: upper, y0: 0, y1: 1,
          layer: 'below', fillcolor: color('interval-fill'),
          line: { color: color('violet'), width: 1, dash: 'dot' },
        });
        traces.push({
          type: 'scatter', mode: 'markers', x: [lower, upper], y: [0, 0],
          customdata: endpoints.map((value) => value === null ? 'indefinido' : value.toPrecision(8)),
          marker: { color: color('violet'), size: 9, symbol: 'circle-open', line: { width: 2 } },
          hovertemplate: 'Extremo x = %{x:.8g}<br>f(x) = %{customdata}<extra></extra>',
        });
      }
      if (overlay) traces.push(...overlay(result, color));
    }
    if (sample && result) {
      traces.push({
        type: 'scatter', mode: 'markers', x: [result.root], y: [result.function_value],
        marker: {
          color: color(result.converged ? 'success' : 'warning'),
          symbol: result.converged ? 'diamond' : 'diamond-open',
          size: 13, line: { width: 2 },
        },
        hovertemplate: 'x ≈ %{x:.9g}<br>f(x) = %{y:.8g}<extra></extra>',
      });
    }

    if (sample !== previousSample) revision += 1;
    previousSample = sample;
    const id = ++renderId;
    queue = queue.then(async () => {
      if (id !== renderId) return;
      await Plotly.react(element, traces, {
        autosize: true,
        uirevision: revision,
        paper_bgcolor: color('plot-background'),
        plot_bgcolor: color('plot-background'),
        font: { family: 'system-ui, sans-serif', color: color('text') },
        margin: { l: 56, r: 20, t: 14, b: 45 },
        xaxis: { ...axes, title: { text: 'x' } },
        yaxis: { ...axes, title: { text: 'f(x)' } },
        showlegend: false, dragmode: mode, hovermode: 'closest', shapes,
      }, config);
      if (id !== renderId) return;
      rootLegend.hidden = !(sample && result);
      if (sample && result) {
        rootLegend.dataset.state = result.converged ? 'success' : 'warning';
        rootLegend.querySelector('span').textContent = result.converged
          ? 'Raíz aproximada'
          : 'Última aproximación';
      }
    }).catch(() => {
      if (id === renderId) onError('No se pudo dibujar la gráfica con esta escala.');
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
    queue = queue.then(() => Plotly.relayout(element, update)).catch(() => {});
  });

  return { draw };
}
