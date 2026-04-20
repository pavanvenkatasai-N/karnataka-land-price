/* charts.js – Homepage city overview chart */

'use strict';

const ACCENT      = '#7c3aed';
const ACCENT_LIGHT = '#9d65ff';
const GREEN       = '#10b981';

let overviewChart = null;

function buildOverviewChart(city) {
  const data   = CITY_DATA_INDEX.filter(d => d.city === city);
  if (!data.length) return;

  // Average by locality
  const localityMap = {};
  data.forEach(d => {
    if (!localityMap[d.locality]) localityMap[d.locality] = { sum: 0, cnt: 0 };
    localityMap[d.locality].sum += d.avg_price;
    localityMap[d.locality].cnt += 1;
  });

  const sorted = Object.entries(localityMap)
    .map(([loc, v]) => ({ locality: loc, avg: v.sum / v.cnt }))
    .sort((a, b) => b.avg - a.avg);

  const labels = sorted.map(d => d.locality);
  const values = sorted.map(d => +d.avg.toFixed(2));

  const ctx = document.getElementById('overviewChart');
  if (!ctx) return;

  if (overviewChart) overviewChart.destroy();

  overviewChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: `Avg Price (₹ Lakhs) – ${city}`,
        data: values,
        backgroundColor: values.map((v, i) =>
          i === 0 ? ACCENT : `rgba(124,58,237,${0.85 - i * 0.07})`
        ),
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ₹${ctx.parsed.y.toFixed(2)} Lakhs`
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(0,0,0,.05)' },
          ticks: { font: { size: 11 } }
        },
        y: {
          grid: { color: 'rgba(0,0,0,.05)' },
          ticks: {
            callback: v => `₹${v}L`,
            font: { size: 11 }
          },
          title: { display: true, text: 'Avg Price (₹ Lakhs)', font: { size: 11 } }
        }
      }
    }
  });
}

// ── Tab clicks ────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const tabs     = document.querySelectorAll('.btn-tab[data-city]');
  const firstTab = tabs[0];

  if (firstTab) {
    buildOverviewChart(firstTab.dataset.city);

    tabs.forEach(btn => {
      btn.addEventListener('click', () => {
        tabs.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        buildOverviewChart(btn.dataset.city);
      });
    });
  }
});
