import Plotly from 'plotly.js-basic-dist-min';

export function createCurveFittingPlot(element, controls, evalLegend, onError) {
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

  function draw(result) {
    const id = ++renderId;
    const traces = [];

    if (result) {
      const residualX = [];
      const residualY = [];
      for (const pt of result.points) {
        residualX.push(pt.x, pt.x, null);
        residualY.push(pt.predicted_y, pt.y, null);
      }

      traces.push(
        {
          type: 'scatter',
          mode: 'lines',
          x: residualX,
          y: residualY,
          connectgaps: false,
          line: { color: color('warning'), width: 1.6, dash: 'dot' },
          hoverinfo: 'skip',
        },
        {
          type: 'scatter',
          mode: 'lines',
          x: result.plot.x,
          y: result.plot.y,
          connectgaps: false,
          line: { color: color('cyan'), width: 2.5 },
          hovertemplate: 'x = %{x:.8g}<br>ŷ(x) = %{y:.8g}<extra></extra>',
        },
        {
          type: 'scatter',
          mode: 'markers',
          x: result.points.map((pt) => pt.x),
          y: result.points.map((pt) => pt.y),
          customdata: result.points.map((pt) => [pt.predicted_y, pt.residual]),
          marker: {
            color: color('violet'),
            size: 10,
            symbol: 'circle',
            line: { color: color('heading'), width: 1 },
          },
          hovertemplate:
            'Observado (%{x:.8g}, %{y:.8g})<br>ŷ = %{customdata[0]:.8g}<br>Residuo = %{customdata[1]:.6g}<extra></extra>',
        },
      );

      const hasEval = result.evaluation_point !== null && result.evaluation_result !== null;
      if (hasEval) {
        traces.push({
          type: 'scatter',
          mode: 'markers',
          x: [result.evaluation_point],
          y: [result.evaluation_result],
          marker: {
            color: color('success'),
            size: 13,
            symbol: 'diamond',
            line: { color: color('heading'), width: 1.5 },
          },
          hovertemplate: 'Predicción<br>x = %{x:.8g}<br>ŷ(x) = %{y:.9g}<extra></extra>',
        });
      }
    }

    queue = queue.then(async () => {
      if (id !== renderId) return;
      await Plotly.react(element, traces, {
        autosize: true,
        paper_bgcolor: color('plot-background'),
        plot_bgcolor: color('plot-background'),
        font: { family: 'system-ui, sans-serif', color: color('text') },
        margin: { l: 56, r: 20, t: 14, b: 45 },
        xaxis: { ...axes, title: { text: 'x' } },
        yaxis: { ...axes, title: { text: 'y' } },
        showlegend: false,
        dragmode: mode,
        hovermode: 'closest',
      }, config);
      if (id !== renderId) return;
      evalLegend.hidden = !(result && result.evaluation_point !== null && result.evaluation_result !== null);
    }).catch(() => {
      if (id === renderId) onError('No se pudo dibujar la gráfica de regresión.');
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
