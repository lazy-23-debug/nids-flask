// ── Live traffic streaming ──────────────────────────────────────────────────
let streamInterval = null;
let streaming = false;
let feedRows = 0;

function formatBadge(label) {
  const map = {
    Normal: 'badge-normal', DoS: 'badge-dos', Probe: 'badge-probe',
    R2L: 'badge-r2l', U2R: 'badge-u2r'
  };
  return `<span class="badge ${map[label] || ''}">${label}</span>`;
}

function buildFeedRow(t) {
  const cls = t.is_attack ? 'attack' : 'normal';
  return `
    <div class="feed-row ${cls}">
      <span class="text-muted">${t.timestamp}</span>
      <span>${t.src_ip}</span>
      <span>${t.dst_ip}</span>
      <span>${t.protocol.toUpperCase()}</span>
      <span>${t.service}</span>
      ${formatBadge(t.predicted)}
      <span>${t.confidence}%</span>
      <span>${t.is_attack ? '<span class="badge badge-dos">ALERT</span>' : '<span class="badge badge-normal">CLEAN</span>'}</span>
    </div>`;
}

function startStream() {
  if (streaming) return;
  streaming = true;
  document.getElementById('stream-btn').textContent = '⏸ Pause';
  document.getElementById('stream-status').style.display = 'flex';
  streamInterval = setInterval(async () => {
    try {
      const r = await fetch('/api/traffic/stream');
      const t = await r.json();
      const feed = document.getElementById('traffic-feed');
      if (feed) {
        feed.insertAdjacentHTML('afterbegin', buildFeedRow(t));
        feedRows++;
        document.getElementById('feed-count').textContent = feedRows;
        const rows = feed.querySelectorAll('.feed-row:not(.feed-header)');
        if (rows.length > 100) rows[rows.length - 1].remove();
      }
      updateStatsBar(t);
    } catch (e) { console.error(e); }
  }, 2000);
}

function stopStream() {
  streaming = false;
  clearInterval(streamInterval);
  document.getElementById('stream-btn').textContent = '▶ Start';
  document.getElementById('stream-status').style.display = 'none';
}

function toggleStream() {
  streaming ? stopStream() : startStream();
}

function updateStatsBar(t) {
  const counters = document.querySelectorAll('[data-counter]');
  counters.forEach(el => {
    const key = el.getAttribute('data-counter');
    const cur = parseInt(el.textContent) || 0;
    if (key === 'total') el.textContent = cur + 1;
    if (key === 'attacks' && t.is_attack) el.textContent = cur + 1;
  });
}

// ── Resolve alert ──────────────────────────────────────────────────────────
async function resolveAlert(id, btn) {
  const r = await fetch(`/alerts/${id}/resolve`, { method: 'POST' });
  const d = await r.json();
  if (d.success) {
    btn.closest('tr').remove();
  }
}

async function deleteAlert(id, btn) {
  if (!confirm('Delete this alert?')) return;
  const r = await fetch(`/alerts/${id}/delete`, { method: 'POST' });
  const d = await r.json();
  if (d.success) btn.closest('tr').remove();
}

// ── Train models ───────────────────────────────────────────────────────────
async function trainModels(btn) {
  btn.disabled = true;
  btn.textContent = 'Training…';
  try {
    const r = await fetch('/api/train', { method: 'POST' });
    const d = await r.json();
    if (d.success) {
      btn.textContent = 'Training complete!';
      setTimeout(() => location.reload(), 1500);
    }
  } catch (e) {
    btn.textContent = 'Error — retry';
    btn.disabled = false;
  }
}

// ── Chart helpers ──────────────────────────────────────────────────────────
function makeDonut(id, labels, data, colors) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{ data, backgroundColor: colors, borderWidth: 2,
                   borderColor: '#161b22', hoverOffset: 6 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right', labels: { color: '#e6edf3', font: { size: 11 }, padding: 12 } }
      },
      cutout: '65%'
    }
  });
}

function makeBar(id, labels, datasets) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  new Chart(ctx, {
    type: 'bar',
    data: { labels, datasets },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { color: '#e6edf3', font: { size: 11 } } } },
      scales: {
        x: { ticks: { color: '#7d8590', maxTicksLimit: 12 }, grid: { color: '#30363d' } },
        y: { ticks: { color: '#7d8590' }, grid: { color: '#30363d' }, beginAtZero: true }
      }
    }
  });
}

function makeLine(id, labels, datasets) {
  const ctx = document.getElementById(id);
  if (!ctx) return;
  new Chart(ctx, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { color: '#e6edf3', font: { size: 11 } } } },
      scales: {
        x: { ticks: { color: '#7d8590', maxTicksLimit: 8 }, grid: { color: '#30363d' } },
        y: { ticks: { color: '#7d8590' }, grid: { color: '#30363d' }, beginAtZero: true }
      },
      elements: { point: { radius: 3 }, line: { tension: .4 } }
    }
  });
}
