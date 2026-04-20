/* main.js – Global interactivity for Karnataka Real Estate Analyzer */

'use strict';

/* ── Locality dropdown population ────────────────────────────────────── */
function populateLocalities(city, selected) {
  const locSelect = document.getElementById('locality');
  if (!locSelect) return;

  locSelect.innerHTML = '<option value="" disabled selected>Loading…</option>';
  locSelect.disabled = true;

  // Use LOCALITIES if injected on predict page
  if (typeof LOCALITIES !== 'undefined' && LOCALITIES[city]) {
    _fillLocalities(locSelect, LOCALITIES[city], selected);
    return;
  }

  // Otherwise fetch from API
  fetch(`/api/localities/${encodeURIComponent(city)}`)
    .then(r => r.json())
    .then(data => _fillLocalities(locSelect, data, selected));
}

function _fillLocalities(select, list, selected) {
  select.innerHTML = '<option value="" disabled selected>Select locality…</option>';
  list.forEach(loc => {
    const opt = document.createElement('option');
    opt.value = loc;
    opt.textContent = loc;
    if (loc === selected) opt.selected = true;
    select.appendChild(opt);
  });
  select.disabled = false;
}

/* ── City select change handler ──────────────────────────────────────── */
const citySelect = document.getElementById('city');
if (citySelect) {
  citySelect.addEventListener('change', function () {
    populateLocalities(this.value);
  });
}

/* ── Form submit loading state ───────────────────────────────────────── */
const predictForm = document.getElementById('predictForm');
if (predictForm) {
  predictForm.addEventListener('submit', function () {
    const btn     = document.getElementById('submitBtn');
    const normal  = document.getElementById('btnNormal');
    const loading = document.getElementById('btnLoading');
    if (btn && normal && loading) {
      btn.disabled = true;
      normal.classList.add('d-none');
      loading.classList.remove('d-none');
    }
  });
}

/* ── Navbar scroll shadow ────────────────────────────────────────────── */
window.addEventListener('scroll', () => {
  const nav = document.getElementById('mainNav');
  if (!nav) return;
  nav.style.boxShadow = window.scrollY > 20
    ? '0 2px 20px rgba(0,0,0,.5)'
    : 'none';
});

/* ── Smooth anchor scroll ────────────────────────────────────────────── */
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', function (e) {
    const target = document.querySelector(this.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

/* ── Number counter animation (hero stats) ───────────────────────────── */
function animateCounters() {
  document.querySelectorAll('.stat-number').forEach(el => {
    const text   = el.textContent.trim();
    const num    = parseFloat(text.replace(/[^0-9.]/g, ''));
    if (isNaN(num)) return;
    const suffix = text.replace(/[0-9.,]/g, '');
    let start    = 0;
    const step   = num / 40;
    const timer  = setInterval(() => {
      start += step;
      if (start >= num) { start = num; clearInterval(timer); }
      el.textContent = (Number.isInteger(num)
        ? Math.round(start).toLocaleString('en-IN')
        : start.toFixed(1)) + suffix;
    }, 25);
  });
}

const statsObserver = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) { animateCounters(); statsObserver.disconnect(); } });
}, { threshold: 0.3 });

const statsSection = document.querySelector('.hero-stats');
if (statsSection) statsObserver.observe(statsSection);

/* ── Chart.js global defaults ────────────────────────────────────────── */
if (typeof Chart !== 'undefined') {
  Chart.defaults.font.family = "'Inter', system-ui, sans-serif";
  Chart.defaults.color       = '#6b7280';
  Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(13,15,20,.92)';
  Chart.defaults.plugins.tooltip.titleColor      = '#ffffff';
  Chart.defaults.plugins.tooltip.bodyColor       = '#c8cdd8';
  Chart.defaults.plugins.tooltip.borderColor     = 'rgba(124,58,237,.3)';
  Chart.defaults.plugins.tooltip.borderWidth     = 1;
  Chart.defaults.plugins.tooltip.padding         = 10;
  Chart.defaults.plugins.tooltip.cornerRadius    = 8;
  Chart.defaults.plugins.legend.labels.boxWidth  = 12;
  Chart.defaults.plugins.legend.labels.padding   = 16;
}
