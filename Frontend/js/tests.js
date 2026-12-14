/* Dashboard de tests — LA CASE BLEUE */
let chartDonut, chartMarker, chartModule;

const $ = s => document.querySelector(s);

function showToast(msg) {
  const t = $('#tToast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => t.classList.remove('show'), 3000);
}

function fmtDate(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  return d.toLocaleString('fr-FR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

function destroyCharts() {
  [chartDonut, chartMarker, chartModule].forEach(c => c && c.destroy());
  chartDonut = chartMarker = chartModule = null;
}

/* ---------- Chargement ---------- */
async function loadResults() {
  $('#tLoader').hidden = false;
  $('#tEmpty').hidden = true;
  $('#tContent').hidden = true;

  try {
    const r = await fetch('/api/tests/results');
    if (r.status === 404) {
      $('#tLoader').hidden = true;
      $('#tEmpty').hidden = false;
      $('#tMeta').textContent = 'Aucun résultat';
      return;
    }
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const data = await r.json();
    renderDashboard(data);
  } catch (e) {
    $('#tLoader').hidden = true;
    $('#tEmpty').hidden = false;
    $('#tMeta').textContent = 'Erreur : ' + e.message;
    console.error(e);
  }
}

/* ---------- Rendu ---------- */
function renderDashboard(d) {
  const s = d.summary;

  // Header meta
  $('#tMeta').innerHTML = `Dernier run : <b>${fmtDate(d.timestamp)}</b> · <b>${d.duration}s</b>`;

  // Cartes de stats
  $('#statTotal').textContent = s.total;
  $('#statPassed').textContent = s.passed;
  $('#statFailed').textContent = s.failed;
  $('#statDuration').textContent = d.duration;

  const pct = n => s.total ? Math.round(n / s.total * 100) + ' %' : '—';
  $('#statPassedPct').textContent = pct(s.passed) + ' du total';
  $('#statFailedPct').textContent = s.failed ? pct(s.failed) + ' du total' : 'Aucun échec 🎉';

  // Charts
  destroyCharts();
  renderDonut(s);
  renderMarkerChart(d.by_marker);
  renderModuleChart(d.by_module);

  // Échecs
  const failed = d.tests.filter(t => t.outcome === 'failed');
  const failedSection = $('#failedSection');
  if (failed.length) {
    failedSection.hidden = false;
    $('#failedCount').textContent = failed.length + ' test' + (failed.length > 1 ? 's' : '');
    $('#failedList').innerHTML = failed.map(t => `
      <div class="t-fail-item">
        <b>${t.module} → ${t.name}</b>
        ${t.error ? `<code>${escapeHtml(t.error)}</code>` : ''}
      </div>`).join('');
  } else {
    failedSection.hidden = true;
  }

  // Liste complète groupée par module
  const byModule = {};
  d.tests.forEach(t => {
    (byModule[t.module] = byModule[t.module] || []).push(t);
  });
  const modules = Object.keys(byModule).sort();
  $('#tTests').innerHTML = modules.map(mod => {
    const tests = byModule[mod];
    const passed = tests.filter(t => t.outcome === 'passed').length;
    const failedM = tests.filter(t => t.outcome === 'failed').length;
    return `
      <div class="t-module">
        <div class="t-module-head" onclick="this.parentElement.classList.toggle('open')">
          <span class="t-module-name">
            <span class="chev">▶</span> ${mod}
          </span>
          <span class="t-module-count">
            <span class="ok">✓ ${passed}</span>
            ${failedM ? `<span class="ko">✗ ${failedM}</span>` : ''}
            <span>· ${tests.length} total</span>
          </span>
        </div>
        <div class="t-module-body">
          ${tests.map(t => `
            <div class="t-test ${t.outcome}">
              <div class="t-test-left">
                <span class="t-test-dot"></span>
                <span class="t-test-name">${t.name}</span>
                ${t.markers.map(m => `<span class="t-test-marker ${m}">${m}</span>`).join('')}
              </div>
              <span class="t-test-duration">${t.duration.toFixed(3)}s</span>
            </div>`).join('')}
        </div>
      </div>`;
  }).join('');

  $('#tFooterTimestamp').textContent = fmtDate(d.timestamp);
  $('#tLoader').hidden = true;
  $('#tContent').hidden = false;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
}

/* ---------- Charts ---------- */
function renderDonut(s) {
  const ctx = $('#chartDonut').getContext('2d');
  chartDonut = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Réussis', 'Échoués', 'Ignorés'],
      datasets: [{
        data: [s.passed, s.failed, s.skipped],
        backgroundColor: ['#176b63', '#b74e43', '#c99c55'],
        borderWidth: 0,
        hoverOffset: 8,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '66%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: { padding: 16, font: { family: 'Inter', size: 12 }, usePointStyle: true, pointStyle: 'circle' },
        },
        tooltip: {
          callbacks: {
            label: c => ` ${c.label} : ${c.raw} (${s.total ? Math.round(c.raw / s.total * 100) : 0}%)`,
          },
        },
      },
    },
  });
}

function renderMarkerChart(byMarker) {
  const order = ['unit', 'integration', 'functional', 'load'];
  const labels = order.filter(m => byMarker[m]);
  const passed = labels.map(m => byMarker[m].passed);
  const failed = labels.map(m => byMarker[m].failed);

  const ctx = $('#chartMarker').getContext('2d');
  chartMarker = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { label: 'Réussis', data: passed, backgroundColor: '#176b63', borderRadius: 6 },
        { label: 'Échoués', data: failed, backgroundColor: '#b74e43', borderRadius: 6 },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { stacked: true, grid: { display: false }, ticks: { font: { family: 'Inter', size: 11 } } },
        y: { stacked: true, beginAtZero: true, ticks: { precision: 0 }, grid: { color: '#eef1ed' } },
      },
      plugins: {
        legend: { position: 'bottom', labels: { font: { family: 'Inter', size: 12 }, usePointStyle: true, pointStyle: 'circle', padding: 14 } },
      },
    },
  });
}

function renderModuleChart(byModule) {
  // Trier par total descendant, prendre top 12
  const entries = Object.entries(byModule)
    .sort((a, b) => b[1].total - a[1].total)
    .slice(0, 12);
  const labels = entries.map(([m]) => m.replace('.py', ''));
  const totals = entries.map(([, v]) => v.total);
  const durations = entries.map(([, v]) => v.duration);

  const ctx = $('#chartModule').getContext('2d');
  chartModule = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Tests',
        data: totals,
        backgroundColor: '#102b35',
        borderRadius: 6,
        barThickness: 20,
      }],
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            afterLabel: c => `Durée cumulée : ${durations[c.dataIndex].toFixed(2)} s`,
          },
        },
      },
      scales: {
        x: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: '#eef1ed' } },
        y: { grid: { display: false }, ticks: { font: { family: 'Inter', size: 12 } } },
      },
    },
  });
}

/* ---------- Lancer les tests ---------- */
async function runTests() {
  const btn = $('#tRun');
  btn.disabled = true;
  const oldHtml = btn.innerHTML;
  btn.innerHTML = '⏳ Exécution…';
  showToast('Tests en cours, merci de patienter…');

  try {
    const r = await fetch('/api/tests/run', { method: 'POST' });
    const body = await r.json().catch(() => ({}));
    if (!r.ok) {
      showToast('❌ ' + (body.detail || 'Erreur ' + r.status));
    } else if (body.ok) {
      showToast('✅ Tous les tests ont réussi');
    } else {
      showToast('❌ Certains tests ont échoué (code ' + body.exit_code + ')');
    }
    await loadResults();
  } catch (e) {
    showToast('❌ Erreur réseau : ' + e.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = oldHtml;
  }
}

/* ---------- Événements ---------- */
document.addEventListener('DOMContentLoaded', () => {
  $('#tRefresh').addEventListener('click', loadResults);
  $('#tRun').addEventListener('click', runTests);
  loadResults();
});