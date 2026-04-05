/* main.js — Dashboard charts (loaded only on dashboard.html) */

const PLOTLY_CONFIG = { responsive: true, displayModeBar: false };

const COLORS = {
  high:   '#dc2626',
  medium: '#f59e0b',
  low:    '#16a34a',
  primary:'#2563eb',
};

/* ── Fetch helpers ──────────────────────────────────────────────────────── */
async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

/* ── KPI cards ──────────────────────────────────────────────────────────── */
async function loadStats() {
  try {
    const d = await fetchJSON('/dashboard/api/stats');
    document.getElementById('kpi-total').textContent  = d.total;
    document.getElementById('kpi-high').textContent   = d.high;
    document.getElementById('kpi-medium').textContent = d.medium;
    document.getElementById('kpi-low').textContent    = d.low;
    document.getElementById('kpi-avg').textContent    =
      d.total === 0 ? 'N/A' : d.avg_probability + '%';
  } catch (e) {
    console.error('Stats error:', e);
  }
}

/* ── Pie chart ───────────────────────────────────────────────────────────── */
async function loadPieChart() {
  try {
    const d = await fetchJSON('/dashboard/api/risk-distribution');
    const hasData = d.values.some(v => v > 0);

    if (!hasData) {
      document.getElementById('chart-pie').innerHTML =
        '<p class="text-center text-muted mt-5">No predictions yet.</p>';
      return;
    }

    Plotly.newPlot('chart-pie', [{
      type: 'pie',
      labels: d.labels,
      values: d.values,
      hole: 0.45,
      marker: { colors: [COLORS.high, COLORS.medium, COLORS.low] },
      textinfo: 'label+percent',
      hovertemplate: '<b>%{label}</b><br>%{value} customers (%{percent})<extra></extra>',
    }], {
      margin: { t: 10, b: 10, l: 10, r: 10 },
      showlegend: true,
      legend: { orientation: 'h', y: -0.1 },
      paper_bgcolor: 'transparent',
    }, PLOTLY_CONFIG);
  } catch (e) {
    console.error('Pie chart error:', e);
  }
}

/* ── Trend line chart ────────────────────────────────────────────────────── */
async function loadTrendChart() {
  try {
    const d = await fetchJSON('/dashboard/api/churn-trend');

    if (d.dates.length === 0) {
      document.getElementById('chart-trend').innerHTML =
        '<p class="text-center text-muted mt-5">No predictions yet.</p>';
      return;
    }

    Plotly.newPlot('chart-trend', [{
      type: 'scatter',
      mode: 'lines+markers',
      x: d.dates,
      y: d.probabilities,
      name: 'Churn Probability (%)',
      line: { color: COLORS.primary, width: 2.5 },
      marker: { size: 6, color: COLORS.primary },
      fill: 'tozeroy',
      fillcolor: 'rgba(37,99,235,0.08)',
      hovertemplate: '<b>%{x}</b><br>Probability: %{y}%<extra></extra>',
    }], {
      margin: { t: 10, b: 40, l: 45, r: 10 },
      xaxis: { title: '', tickangle: -30, tickfont: { size: 10 } },
      yaxis: { title: 'Churn %', range: [0, 100] },
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
    }, PLOTLY_CONFIG);
  } catch (e) {
    console.error('Trend chart error:', e);
  }
}

/* ── Feature importance bar chart ───────────────────────────────────────── */
async function loadImportanceChart() {
  try {
    const d = await fetchJSON('/dashboard/api/feature-importance');

    if (d.features.length === 0) {
      document.getElementById('chart-importance').innerHTML =
        '<p class="text-center text-muted mt-5">Model not trained yet.</p>';
      return;
    }

    Plotly.newPlot('chart-importance', [{
      type: 'bar',
      x: d.importance,
      y: d.features,
      orientation: 'h',
      marker: {
        color: d.importance,
        colorscale: [[0, '#bfdbfe'], [1, COLORS.primary]],
      },
      hovertemplate: '<b>%{y}</b><br>Importance: %{x:.2f}%<extra></extra>',
    }], {
      margin: { t: 10, b: 30, l: 150, r: 30 },
      xaxis: { title: 'Relative Importance (%)', ticksuffix: '%' },
      yaxis: { autorange: 'reversed' },
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
    }, PLOTLY_CONFIG);
  } catch (e) {
    console.error('Importance chart error:', e);
  }
}

/* ── Init ────────────────────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  loadStats();
  loadPieChart();
  loadTrendChart();
  loadImportanceChart();
});
