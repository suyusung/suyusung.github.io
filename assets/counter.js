// Footer visit counter (abacus.dev backend). Same browser counts once per day;
// hidden automatically if the backend is unreachable (e.g., some CN networks).
(function () {
  var el = document.getElementById('site-visits');
  if (!el) return;
  var url = 'https://abacus.jasoncameron.dev/hit/suyusung.com/total';
  var dedupKey = 'suvisits-' + new Date().toISOString().slice(0, 10);
  var counted = false;
  try { counted = localStorage.getItem(dedupKey) === '1'; } catch (e) {}
  if (counted) url += '?increment=false';
  fetch(url)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      if (typeof d.value !== 'number') return;
      el.textContent = d.value.toLocaleString() + ' visits';
      try { localStorage.setItem(dedupKey, '1'); } catch (e) {}
    })
    .catch(function () { /* leave empty */ });
})();
