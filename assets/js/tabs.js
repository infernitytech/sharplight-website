// Tabs (#2463, benchmark page): every [data-tabs] container gets a tab list built from its direct [data-tab-panel]
// children (label: data-tab-label). Without JavaScript all panels stay visible one after another. Containers can nest
// (category tabs with sub-tabs). A #hash that points into a panel opens it (and its parents); choosing a tab puts the
// panel's id into the URL so the view can be linked.
(function () {
  'use strict';
  var groups = [];
  [].forEach.call(document.querySelectorAll('[data-tabs]'), function (box, n) {
    var panels = [].filter.call(box.children, function (el) { return el.hasAttribute('data-tab-panel'); });
    if (panels.length < 2) return;
    var list = document.createElement('div');
    list.className = 'tablist';
    list.setAttribute('role', 'tablist');
    if (box.dataset.tabsLabel) list.setAttribute('aria-label', box.dataset.tabsLabel);
    var tabs = panels.map(function (p, i) {
      if (!p.id) p.id = 'tabpanel-' + n + '-' + i;
      var t = document.createElement('button');
      t.type = 'button';
      t.id = p.id + '-tab';
      t.setAttribute('role', 'tab');
      t.setAttribute('aria-controls', p.id);
      t.textContent = p.dataset.tabLabel || ('Tab ' + (i + 1));
      p.setAttribute('role', 'tabpanel');
      p.setAttribute('aria-labelledby', t.id);
      list.appendChild(t);
      return t;
    });
    box.insertBefore(list, box.firstChild);
    box.classList.add('tabs-on');
    var g = { panels: panels, tabs: tabs, show: function (i, push) {
      panels.forEach(function (p, j) {
        p.hidden = j !== i;
        tabs[j].setAttribute('aria-selected', j === i ? 'true' : 'false');
        tabs[j].tabIndex = j === i ? 0 : -1;
      });
      if (push) history.replaceState(null, '', location.pathname + location.search + '#' + panels[i].id);
    } };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { g.show(i, true); });
      t.addEventListener('keydown', function (e) {
        var j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
        if (j === null) return;
        e.preventDefault();
        j = (j + tabs.length) % tabs.length;
        g.show(j, true);
        tabs[j].focus();
      });
    });
    g.show(0, false);
    groups.push(g);
  });

  // Open every panel that contains the element a #hash points to (outer tabs first).
  function reveal() {
    var id = location.hash ? decodeURIComponent(location.hash.slice(1)) : '';
    var el = id && document.getElementById(id);
    if (!el) return;
    groups.forEach(function (g) {
      for (var i = 0; i < g.panels.length; i++) if (g.panels[i].contains(el)) { g.show(i, false); break; }
    });
    if (el.scrollIntoView) el.scrollIntoView();
  }
  reveal();
  window.addEventListener('hashchange', reveal);
})();
