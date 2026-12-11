import Plotly from 'plotly.js-basic-dist-min';

export function createTaylorPlot(element, controls, partialsLegend, errorLegend, onError) {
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
  let renderId = 0;
  let lastYRange;

  function computeYRange(exactY, centerValue, exactPoint, approxPoint) {
    const reference = exactY.filter((val) => val !== null && Number.isFinite(val));
    if (Number.isFinite(centerValue)) reference.push(centerValue);
    if (Number.isFinite(exactPoint)) reference.push(exactPoint);
    if (Number.isFinite(approxPoint)) reference.push(approxPoint);
    if (reference.length < 2) return undefined;

    const minY = Math.min(...reference);
    const maxY = Math.max(...reference);
    const span = maxY - minY || Math.max(Math.abs(maxY) * 0.5, 1);
    const pad = span * 0.35;
    return [minY - pad, maxY + pad];
  }

  function draw(result) {
    const id = ++renderId;
    const traces = [];

    if (result) {
      const {
        center,
        evaluation_point: evalX,
        order,
        exact_value: exactVal,
        approximation: approxVal,
        absolute_error: absError,
        plot,
      } = result;

      for (const curve of plot.intermediate_curves) {
        traces.push({
          type: 'scatter',
          mode: 'lines',
          x: plot.x,
          y: curve.y,
          connectgaps: false,
          line: { color: color('axis-zero'), width: 1.4, dash: 'dot' },
          hovertemplate: `Orden ${curve.order}<br>x = %{x:.8g}<br>T_${curve.order}(x) = %{y:.8g}<extra></extra>`,
        });
      }

      traces.push(
        {
          type: 'scatter',
          mode: 'lines',
          x: plot.x,
          y: plot.exact_y,
          connectgaps: false,
          line: { color: color('cyan'), width: 2.5 },
          hovertemplate: 'Función exacta<br>x = %{x:.8g}<br>f(x) = %{y:.8g}<extra></extra>',
        },
        {
          type: 'scatter',
          mode: 'lines',
          x: plot.x,
          y: plot.taylor_y,
          connectgaps: false,
          line: { color: color('violet'), width: 2.4, dash: 'dash' },
          hovertemplate: `Polinomio T_${order}<br>x = %{x:.8g}<br>T_${order}(x) = %{y:.8g}<extra></extra>`,
        },
      );

      if (absError > 0) {
        traces.push({
          type: 'scatter',
          mode: 'lines',
          x: [evalX, evalX],
          y: [approxVal, exactVal],
          line: { color: color('warning'), width: 2, dash: 'dot' },
          hoverinfo: 'skip',
        });
      }

      traces.push(
        {
          type: 'scatter',
          mode: 'markers',
          x: [center],
          y: [plot.center_value],
          marker: { color: color('violet'), size: 10, symbol: 'circle-open', line: { width: 2 } },
          hovertemplate: 'Centro x₀ = %{x:.8g}<br>f(x₀) = %{y:.8g}<extra></extra>',
        },
        {
          type: 'scatter',
          mode: 'markers',
          x: [evalX],
          y: [exactVal],
          marker: { color: color('cyan'), size: 8, symbol: 'circle' },
          hovertemplate: 'Exacto en x = %{x:.8g}<br>f(x) = %{y:.9g}<extra></extra>',
        },
        {
          type: 'scatter',
          mode: 'markers',
          x: [evalX],
          y: [approxVal],
          marker: { color: color('success'), size: 12, symbol: 'diamond', line: { width: 1.5, color: color('heading') } },
          hovertemplate: `Aproximación en x = %{x:.8g}<br>T_${order}(x) ≈ %{y:.9g}<extra></extra>`,
        },
      );
    }

    lastYRange = result
      ? computeYRange(result.plot.exact_y, result.plot.center_value, result.exact_value, result.approximation)
      : undefined;

    queue = queue.then(async () => {
      if (id !== renderId) return;
      await Plotly.react(element, traces, {
        autosize: true,
        paper_bgcolor: color('plot-background'),
        plot_bgcolor: color('plot-background'),
        font: { family: 'system-ui, sans-serif', color: color('text') },
        margin: { l: 56, r: 20, t: 14, b: 45 },
        xaxis: { ...axes, title: { text: 'x' } },
        yaxis: {
          ...axes,
          title: { text: 'y' },
          ...(lastYRange ? { range: lastYRange, autorange: false } : { autorange: true }),
        },
        showlegend: false,
        dragmode: mode,
        hovermode: 'closest',
      }, config);
      if (id !== renderId) return;
      partialsLegend.hidden = !(result && result.plot.intermediate_curves.length > 0);
      errorLegend.hidden = !(result && result.absolute_error > 0);
    }).catch(() => {
      if (id === renderId) onError('No se pudo dibujar la gráfica de Taylor con esta escala.');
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
      ? (lastYRange
        ? { 'xaxis.autorange': true, 'yaxis.autorange': false, 'yaxis.range': lastYRange }
        : { 'xaxis.autorange': true, 'yaxis.autorange': true })
      : { dragmode: mode };
    queue = queue.then(() => Plotly.relayout(element, update)).catch(() => {});
  });

  return { draw };
}
