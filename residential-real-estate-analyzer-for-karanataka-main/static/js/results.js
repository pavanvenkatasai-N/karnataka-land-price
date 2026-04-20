/* results.js – Charts for the prediction results page */

'use strict';

document.addEventListener('DOMContentLoaded', () => {
  if (typeof RESULT_DATA === 'undefined') return;

  const {
    city, locality, currentPrice, price5yr, price10yr,
    annualGrowth, comparison, avgPrices, trend, selectedLocality
  } = RESULT_DATA;

  const PURPLE  = '#7c3aed';
  const GREEN   = '#10b981';
  const AMBER   = '#f59e0b';
  const BLUE    = '#3b82f6';
  const GRAY    = '#d1d5db';

  /* ── 1. Price Forecast Chart (line) ──────────────────────────────── */
  const fCtx = document.getElementById('forecastChart');
  if (fCtx) {
    new Chart(fCtx, {
      type: 'line',
      data: {
        labels: ['Now (2024)', '5 Years (2029)', '10 Years (2034)'],
        datasets: [{
          label: 'Predicted Price (₹ Lakhs)',
          data:  [currentPrice, price5yr, price10yr],
          borderColor:           PURPLE,
          backgroundColor:       'rgba(124,58,237,.12)',
          pointBackgroundColor:  [PURPLE, GREEN, AMBER],
          pointBorderColor:      '#fff',
          pointBorderWidth:      2,
          pointRadius:           8,
          fill:                  true,
          tension:               0.4,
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
          x: { grid: { color: 'rgba(0,0,0,.06)' } },
          y: {
            grid: { color: 'rgba(0,0,0,.06)' },
            ticks: { callback: v => `₹${v}L` },
            title: { display: true, text: '₹ Lakhs', font: { size: 11 } }
          }
        }
      }
    });
  }

  /* ── 2. Locality Comparison Chart (horizontal bar) ───────────────── */
  const cCtx = document.getElementById('comparisonChart');
  if (cCtx && comparison.length) {
    // Include selected locality at top
    const allLocs = [
      { locality: selectedLocality, price: currentPrice, isSelected: true },
      ...comparison.slice(0, 9)
    ];

    new Chart(cCtx, {
      type: 'bar',
      data: {
        labels: allLocs.map(d => d.locality),
        datasets: [{
          label: 'Estimated Price (₹ Lakhs)',
          data:  allLocs.map(d => d.price),
          backgroundColor: allLocs.map(d =>
            d.isSelected ? PURPLE : 'rgba(124,58,237,.45)'
          ),
          borderRadius: 5,
          borderSkipped: false,
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: ctx => ` ₹${ctx.parsed.x.toFixed(2)} Lakhs`
            }
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(0,0,0,.06)' },
            ticks: { callback: v => `₹${v}L`, font: { size: 11 } }
          },
          y: { grid: { display: false }, ticks: { font: { size: 11 } } }
        }
      }
    });
  }

  /* ── 3. Average Price by Locality chart (bar) ────────────────────── */
  const aCtx = document.getElementById('avgPriceChart');
  if (aCtx && avgPrices.length) {
    const labels  = avgPrices.map(d => d.locality);
    const values  = avgPrices.map(d => d.avg_price);
    const colors  = labels.map(l =>
      l === selectedLocality ? PURPLE : 'rgba(59,130,246,.65)'
    );

    new Chart(aCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Avg Market Price (₹ Lakhs)',
          data: values,
          backgroundColor: colors,
          borderRadius: 5,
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
            grid: { display: false },
            ticks: { font: { size: 10 } }
          },
          y: {
            grid: { color: 'rgba(0,0,0,.06)' },
            ticks: { callback: v => `₹${v}L`, font: { size: 11 } },
            title: { display: true, text: '₹ Lakhs', font: { size: 11 } }
          }
        }
      }
    });
  }

  /* ── 4. Price Trend by Year Built (line) ─────────────────────────── */
  const tCtx = document.getElementById('trendChart');
  if (tCtx && trend.length) {
    new Chart(tCtx, {
      type: 'line',
      data: {
        labels: trend.map(d => d.year),
        datasets: [{
          label: 'Avg Price by Year Built (₹ Lakhs)',
          data:   trend.map(d => d.avg_price),
          borderColor:       GREEN,
          backgroundColor:   'rgba(16,185,129,.1)',
          pointBackgroundColor: GREEN,
          pointRadius:       4,
          fill:              true,
          tension:           0.35,
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: ctx => `Year Built: ${ctx[0].label}`,
              label: ctx => ` Avg ₹${ctx.parsed.y.toFixed(2)} Lakhs`
            }
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(0,0,0,.06)' },
            ticks: { font: { size: 10 } }
          },
          y: {
            grid: { color: 'rgba(0,0,0,.06)' },
            ticks: { callback: v => `₹${v}L`, font: { size: 11 } }
          }
        }
      }
    });
  }
});
