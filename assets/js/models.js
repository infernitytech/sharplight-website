(function () {
  'use strict';
  var root = document.querySelector('[data-models]');
  if (!root) return;
  var rows = [].slice.call(root.querySelectorAll('tbody tr'));
  var f = {};
  [].forEach.call(root.querySelectorAll('[data-f]'), function (el) { f[el.dataset.f] = el; });
  var count = root.querySelector('[data-m-count]'), empty = root.querySelector('[data-m-empty]');
  var elsewhere = root.querySelector('[data-m-elsewhere]'), allBtn = root.querySelector('[data-m-all]');
  var resetBtn = root.querySelector('[data-m-reset]'), panel = root.querySelector('[data-m-panel]');
  var tablist = root.querySelector('[data-m-tabs]');
  var tabs = tablist ? [].slice.call(tablist.querySelectorAll('[role=tab]')) : [];

  // Tabs replace the task select once JavaScript runs; the select stays as the hidden source of truth.
  if (tablist) {
    tablist.hidden = false;
    root.querySelector('[data-m-kind-select]').hidden = true;
  }

  var params = new URLSearchParams(location.search);
  ['kind', 'level', 'format', 'provider', 'license', 'q'].forEach(function (k) { if (params.get(k) && f[k]) f[k].value = params.get(k); });
  // A #model-id link opens the model's own task tab so the row is visible.
  var target = location.hash ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
  if (target && target.dataset.kind && f.kind.value && f.kind.value !== target.dataset.kind) f.kind.value = target.dataset.kind;

  function has(attr, v) { return (' ' + attr + ' ').indexOf(' ' + v + ' ') >= 0; }
  function words() { return f.q.value.trim().toLowerCase().split(/\s+/).filter(Boolean); }
  function matchesSearch(d, w) { for (var i = 0; i < w.length; i++) if (d.q.indexOf(w[i]) < 0) return false; return true; }
  function matchesFilters(d) {
    return (!f.level.value || d.level === f.level.value) && (!f.format.value || has(d.formats, f.format.value)) &&
      (!f.provider.value || has(d.providers, f.provider.value)) && (!f.license.value || d.license === f.license.value);
  }
  function tabLabel(kind) {
    for (var i = 0; i < tabs.length; i++) if (tabs[i].dataset.kind === kind) return tabs[i].firstChild.textContent.trim();
    return kind;
  }

  function apply() {
    var w = words(), kind = f.kind.value, n = 0, total = 0, perKind = {};
    rows.forEach(function (r) {
      var d = r.dataset;
      var ok = matchesFilters(d) && matchesSearch(d, w);
      if (ok) { total++; perKind[d.kind] = (perKind[d.kind] || 0) + 1; }
      ok = ok && (!kind || d.kind === kind);
      r.hidden = !ok; if (ok) n++;
    });
    tabs.forEach(function (t) {
      var sel = t.dataset.kind === kind, c = t.dataset.kind ? (perKind[t.dataset.kind] || 0) : total;
      t.setAttribute('aria-selected', sel ? 'true' : 'false');
      t.tabIndex = sel ? 0 : -1;
      t.querySelector('[data-m-n]').textContent = c;
      t.classList.toggle('m-none', c === 0);
      if (sel && panel) panel.setAttribute('aria-labelledby', t.id);
    });
    root.classList.toggle('m-one-kind', !!kind);
    var filtered = w.length || f.level.value || f.format.value || f.provider.value || f.license.value;
    var base = kind ? rows.filter(function (r) { return r.dataset.kind === kind; }).length : rows.length;
    var where = kind ? ' in ' + tabLabel(kind) : '';
    count.textContent = filtered
      ? n + ' of ' + base + ' models' + where + ' match' + (kind && total > n ? ' (' + total + ' across all tasks)' : '')
      : base + ' models' + where;
    empty.hidden = n !== 0;
    elsewhere.hidden = !(n === 0 && kind && total > 0);
    if (!elsewhere.hidden) allBtn.textContent = 'Show the ' + total + (total === 1 ? ' match' : ' matches') + ' in other tasks';
    resetBtn.hidden = !filtered;
    var p = new URLSearchParams();
    Object.keys(f).forEach(function (k) { if (f[k].value) p.set(k, f[k].value); });
    history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') + location.hash);
  }

  function select(kind, focus) {
    f.kind.value = kind;
    apply();
    if (focus) tabs.forEach(function (t) { if (t.dataset.kind === kind) t.focus(); });
  }

  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(t.dataset.kind, false); });
    t.addEventListener('keydown', function (e) {
      var j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : -1;
      if (j === -1 && e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      select(tabs[(j + tabs.length) % tabs.length].dataset.kind, true);
    });
  });
  allBtn.addEventListener('click', function () { select('', true); });
  resetBtn.addEventListener('click', function () {
    ['q', 'level', 'format', 'provider', 'license'].forEach(function (k) { f[k].value = ''; });
    apply(); f.q.focus();
  });
  Object.keys(f).forEach(function (k) { f[k].addEventListener('input', apply); f[k].addEventListener('change', apply); });
  f.q.addEventListener('keydown', function (e) { if (e.key === 'Escape' && f.q.value) { e.preventDefault(); f.q.value = ''; apply(); } });
  document.addEventListener('keydown', function (e) {
    var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
    if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); f.q.focus(); f.q.select(); }
  });
  apply();
  if (target) target.scrollIntoView();
})();
