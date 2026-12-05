// Sizing helper of the Enterprise page's licensing section (#1727): hardware rows + users -> capacity units, the
// edition that fits, and a prefilled quote request. Rules and device list come from _data/licensing.yml (#lic-data).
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
    var ed, note;
    if (gpus <= L.community.gpus && cpuNodes <= 1 && users <= L.community.users) {
      ed = 'Community';
      note = 'Free on one node with up to ' + L.community.gpus + ' GPUs and ' + L.community.users + ' users, also in production. Download it and start; ask for a quote when you grow.';
    } else if (cu <= L.standard.cu && users <= L.standard.users) {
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
    var body = 'Hello,\n\nplease send us a quote for Sharplight Server.\n\nHardware running models:\n' +
      (lines.length ? lines.join('\n') : '- (not decided yet)') +
      '\nCapacity units: ' + cu + '\nPeople who sign in: ' + users + '\nEdition: ' + ed +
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
