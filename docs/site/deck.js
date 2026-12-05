/* The deck: fills every number from deck-data.js (built from the real runs), moves between slides, opens the report. */
const D = window.DECK;
const slides = [].slice.call(document.querySelectorAll('section'));
const dots = document.getElementById('d');
let at = 0;

/* a data-n path such as totals.resolved is read from the data, never typed in the page */
function value(path) {
  const v = path.split('.').reduce((o, k) => (o == null ? o : o[k]), D);
  if (typeof v === 'boolean') return v ? 'yes' : 'no';
  return typeof v === 'number' && v > 999 ? v.toLocaleString('en-US') : String(v);
}
document.querySelectorAll('[data-n]').forEach((e) => { e.textContent = value(e.dataset.n); });

/* slide 3: one card per scenario, tagged asked (the brief) or added (by me), with its outcome, all read from the runs */
document.getElementById('scn').innerHTML = Object.entries(D.runs).map(([name, r]) => {
  const ok = r.status === 'RESOLVED';
  return '<div class="sc4 ' + (ok ? 'ok' : 'w') + '"><div class="top">'
    + '<span class="tg ' + (r.from_brief ? 'asked' : 'added') + '">' + (r.from_brief ? 'asked' : 'added') + '</span>'
    + '<small>' + (r.from_brief ? 'by the brief' : 'by me') + '</small>'
    + '<span class="chip ' + (ok ? 'ok' : 'w') + '">' + (ok ? 'resolved' : 'escalated') + '</span></div>'
    + '<b>' + name + '</b><span>' + r.what + '</span><small>' + r.steps + ' steps</small></div>';
}).join('');

/* the benchmark of #115 has its own numbers when it ran; until then the slides say so */
const bm = D.benchmark.state === 'ready' ? (D.benchmark.summary || 'see the benchmark') : 'in progress';
document.querySelectorAll('[data-bm]').forEach((e) => { e.textContent = bm; });

slides.forEach(() => dots.appendChild(document.createElement('i')));
function go(k) {
  at = Math.max(0, Math.min(slides.length - 1, k));
  slides.forEach((e, j) => e.classList.toggle('on', j === at));
  [].forEach.call(dots.children, (e, j) => { e.className = j === at ? 'on' : ''; });
  document.getElementById('cnt').textContent = (at + 1) + ' / ' + slides.length;
  document.getElementById('bar').style.width = ((at + 1) / slides.length * 100) + '%';
  document.getElementById('p').disabled = at === 0;
  document.getElementById('n').disabled = at === slides.length - 1;
  history.replaceState(null, '', '#' + (at + 1));
}
document.getElementById('p').onclick = () => go(at - 1);
document.getElementById('n').onclick = () => go(at + 1);

/* the real report opens over slide 6, so the talk never leaves the deck */
const ov = document.getElementById('ov');
const frame = document.getElementById('ovf');
function openReport() {
  if (!frame.src || frame.src === location.href) frame.src = document.getElementById('ovfb').href;
  ov.classList.add('on');
  ov.setAttribute('aria-hidden', 'false');
}
function closeReport() {
  ov.classList.remove('on');
  ov.setAttribute('aria-hidden', 'true');
}
document.getElementById('repo').addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); openReport(); });
document.getElementById('ovx').onclick = closeReport;
ov.addEventListener('click', (e) => { if (e.target === ov) closeReport(); });

document.addEventListener('keydown', (e) => {
  if (ov.classList.contains('on')) { if (e.key === 'Escape') closeReport(); return; }
  if (['ArrowRight', 'PageDown', ' '].indexOf(e.key) > -1) { e.preventDefault(); go(at + 1); }
  if (['ArrowLeft', 'PageUp'].indexOf(e.key) > -1) go(at - 1);
});
document.querySelector('main').addEventListener('click', (e) => {
  if (e.target.closest('a')) return;
  go(e.clientX > innerWidth / 2 ? at + 1 : at - 1);
});
if (/open/.test(location.search)) setTimeout(openReport, 50);
if (/still/.test(location.search)) document.body.classList.add('still');
go((parseInt(location.hash.slice(1), 10) || 1) - 1);
window.addEventListener('hashchange', () => go((parseInt(location.hash.slice(1), 10) || 1) - 1));
