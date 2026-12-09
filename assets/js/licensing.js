// Price calculator of the Sharplight Server page (/server/)'s licensing section (#1727, prices #1701): hardware rows + users -> capacity
// units, the edition that fits, the yearly list price of Standard and Enterprise (unit price, graduated user bands,
// minimum), and a prefilled quote request. Rules, prices and devices come from _data/licensing.yml (#lic-data).
(function () {
  var form = document.getElementById('lic-calc');
  var dataEl = document.getElementById('lic-data');
  if (!form || !dataEl) return;
  var L = JSON.parse(dataEl.textContent);
  var rows = document.getElementById('lic-rows');
  var usersIn = document.getElementById('lic-users-n');
  var nf = new Intl.NumberFormat('en');
  var uid = 0;

  function unitsOf(d) {
    if (!d) return 0;
    if (d.cpu) return L.cu.cpu_worker;
    var mem = d.unified ? d.mem * L.cu.unified_share : d.mem;
    return Math.min(L.cu.cap, Math.ceil(mem / L.cu.gb));
  }
  function deviceById(id) {
    for (var i = 0; i < L.devices.length; i++) if (L.devices[i].id === id) return L.devices[i];
    return null;
  }
  var P = L.prices;
  var eur = new Intl.NumberFormat('en', { maximumFractionDigits: 0 });
  function money(v) { return P.currency + eur.format(Math.round(v)); }
  // Yearly user price: each user at the share of the band it falls in.
  function usersYear(users, perMonth) {
    var sum = 0;
    P.user_bands.forEach(function (b) {
      var hi = b.to ? Math.min(users, b.to) : users;
      var n = hi - b.from + 1;
      if (n > 0) sum += n * perMonth * b.share * 12;
    });
    return sum;
  }
  // Yearly list price of an edition: capacity + users, at least the minimum.
  function price(ed, cu, users) {
    var cap = cu * ed.cu_month * 12, usr = usersYear(users, ed.user_month);
    return { cap: cap, users: usr, total: Math.max(ed.min_year, cap + usr), min: cap + usr < ed.min_year };
  }

  function count(input) {
    var n = parseInt(input.value, 10);
    return isFinite(n) && n > 0 ? n : 0;
  }

  function addRow(id, n) {
    uid++;
    var li = document.createElement('li');
    var sel = document.createElement('select');
    sel.id = 'lic-dev-' + uid;
    sel.setAttribute('aria-label', 'Device');
    L.devices.forEach(function (d) {
      var o = document.createElement('option');
      var u = unitsOf(d);
      o.value = d.id;
      o.textContent = d.name + (d.cpu ? '' : ' · ' + d.mem + ' GB' + (d.unified ? ' unified' : '')) + ' · ' + u + (u === 1 ? ' unit' : ' units');
      sel.appendChild(o);
    });
    sel.value = id;
    var num = document.createElement('input');
    num.type = 'number'; num.min = '0'; num.step = '1'; num.value = String(n); num.inputMode = 'numeric';
    num.setAttribute('aria-label', 'Number of devices');
    var del = document.createElement('button');
    del.type = 'button'; del.className = 'lic-del'; del.textContent = '×';
    del.setAttribute('aria-label', 'Remove this hardware');
    del.addEventListener('click', function () { li.remove(); update(); });
    li.appendChild(sel); li.appendChild(num); li.appendChild(del);
    rows.appendChild(li);
  }

  function update() {
    var cu = 0, gpus = 0, cpuNodes = 0, lines = [];
    rows.querySelectorAll('li').forEach(function (li) {
      var d = deviceById(li.querySelector('select').value);
      var n = count(li.querySelector('input'));
      if (!d || !n) return;
      cu += n * unitsOf(d);
      if (d.cpu) cpuNodes += n; else gpus += n;
      lines.push('- ' + n + ' x ' + d.name + (d.cpu ? '' : ' (' + d.mem + ' GB' + (d.unified ? ' unified' : '') + ')'));
    });
    var users = count(usersIn);
    var ed, note, fitsStandard = cu <= L.standard.cu && users <= L.standard.users;
    if (gpus <= L.community.gpus && cu <= L.community.cu && cpuNodes <= 1 && users <= L.community.users) {
      ed = 'Community';
      note = 'Free on one node with up to ' + L.community.gpus + ' GPUs (' + L.community.cu + ' capacity units), ' + L.community.users + ' users and ' + nf.format(L.documents.community) + ' knowledge documents, also in production. Download it and start; ask for a quote when you grow.';
    } else if (fitsStandard) {
      ed = 'Standard or Enterprise';
      note = 'Fits Standard on up to ' + L.standard.nodes + ' nodes at one site. Enterprise adds unlimited accounts, several sites and 24/7 support.';
    } else {
      ed = 'Enterprise';
      note = 'Above Standard’s ' + L.standard.cu + ' capacity units or ' + nf.format(L.standard.users) + ' users, so Enterprise.';
    }
    document.getElementById('lic-cu').textContent = nf.format(cu) + ' (' + nf.format(cu * L.cu.gb) + ' GB counted)';
    document.getElementById('lic-u').textContent = nf.format(users);
    document.getElementById('lic-ed').textContent = ed;
    document.getElementById('lic-note').textContent = note;
    var ps = price(P.standard, cu, users), pe = price(P.enterprise, cu, users);
    function line(name, p) {
      return name + ': ' + nf.format(cu) + (cu === 1 ? ' unit ' : ' units ') + money(p.cap) + ' + ' + nf.format(users) +
        (users === 1 ? ' user ' : ' users ') + money(p.users) + (p.min ? ' = ' + money(p.cap + p.users) + ', so the minimum applies' : '') + '.';
    }
    document.getElementById('lic-ps').textContent = fitsStandard ? money(ps.total) : 'above Standard’s limits';
    document.getElementById('lic-pe').textContent = money(pe.total);
    document.getElementById('lic-break').textContent = (fitsStandard ? line('Standard', ps) + ' ' : '') + line('Enterprise', pe) +
      ' List prices per year, excluding VAT, from ' + P.effective + '.';
    var body = 'Hello,\n\nplease send us a quote for Sharplight Server.\n\nHardware running models:\n' +
      (lines.length ? lines.join('\n') : '- (not decided yet)') +
      '\nCapacity units: ' + cu + '\nPeople who use it (our chat or an assistant of their own): ' + users + '\nEdition: ' + ed +
      '\nList price per year: ' + (fitsStandard ? 'Standard ' + money(ps.total) + ', ' : '') + 'Enterprise ' + money(pe.total) +
      '\n\nOrganization:\nModels we plan to run:\n';
    document.getElementById('lic-quote').href = 'mailto:' + form.getAttribute('data-mail') +
      '?subject=' + encodeURIComponent('Sharplight Server quote') + '&body=' + encodeURIComponent(body);
  }

  document.getElementById('lic-add').addEventListener('click', function () {
    addRow('rtxpro6000', 1); update();
    var sels = rows.querySelectorAll('select');
    sels[sels.length - 1].focus();
  });
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('submit', function (e) { e.preventDefault(); });
  addRow('rtxpro6000', 2);
  form.hidden = false;
  update();
})();
