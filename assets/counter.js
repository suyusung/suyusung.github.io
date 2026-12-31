// Footer visit counter (abacus.dev backend). Each browser counts at most once
// per day (cached locally; repeat visits read the cache, no extra hit). Hidden
// automatically if the backend is unreachable (e.g., some CN networks).
(function () {
  var el = document.getElementById('site-visits');
  if (!el) return;
  var today = new Date().toISOString().slice(0, 10);
  var cache = null;
  try { cache = JSON.parse(localStorage.getItem('suvisits-cache') || 'null'); } catch (e) {}
  function render(v) { el.textContent = v.toLocaleString() + ' visits'; }
  if (cache && cache.day === today && typeof cache.value === 'number') {
    render(cache.value);
    return;
  }
  fetch('https://abacus.jasoncameron.dev/hit/suyusung.com/total')
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      if (typeof d.value !== 'number') return;
      render(d.value);
      try { localStorage.setItem('suvisits-cache', JSON.stringify({ day: today, value: d.value })); } catch (e) {}
    })
    .catch(function () { /* leave empty */ });
})();
