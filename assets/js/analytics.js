// Google Analytics 4 behind a consent banner (#2602). Loaded only when _config.yml analytics.ga_id is set
// (_includes/analytics.html). Rules:
// - nothing is requested from Google and no cookie is set before the visitor clicks "Accept";
// - the choice is kept in localStorage "sl-consent" ({v, analytics, t}) and asked again after 12 months;
// - "Decline" and "Accept" look the same; a Global Privacy Control signal counts as "Decline" until the visitor
//   accepts through "Cookie settings" (footer, [data-consent-open]);
// - withdrawing consent stops further hits and deletes the _ga cookies.
// Download tracking: every click on a download link sends the event "sharplight_download" (see CLAUDE.md for the parameters);
// copying an install command from a code block sends "sharplight_install_copy".
(function () {
  'use strict';
  var cfgEl = document.getElementById('sl-analytics');
  if (!cfgEl) return;
  var cfg;
  try { cfg = JSON.parse(cfgEl.textContent); } catch (e) { return; }
  var id = String(cfg.id || '');
  if (!/^G-[A-Z0-9]+$/.test(id)) return;
  var dlBase = String(cfg.downloadBase || '').replace(/\/+$/, '');

  var KEY = 'sl-consent', VERSION = 1, MAX_AGE = 365 * 24 * 3600 * 1000;
  var banner = document.querySelector('[data-consent]');
  var loaded = false, granted = false;

  function readChoice() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (v && v.v === VERSION && typeof v.analytics === 'boolean' && typeof v.t === 'number' && Date.now() - v.t < MAX_AGE) return v.analytics;
    } catch (e) {}
    return null;
  }
  function saveChoice(on) {
    try { localStorage.setItem(KEY, JSON.stringify({ v: VERSION, analytics: on, t: Date.now() })); } catch (e) {}
  }

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }

  function load() {
    window['ga-disable-' + id] = false;
    if (loaded) { gtag('consent', 'update', { analytics_storage: 'granted' }); return; }
    loaded = true;
    window.gtag = gtag;
    gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gtag('js', new Date());
    gtag('config', id, { cookie_flags: 'SameSite=Lax;Secure', allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(s);
  }

  function deleteGaCookies() {
    var names = document.cookie.split(';').map(function (c) { return c.split('=')[0].trim(); })
      .filter(function (n) { return n === '_ga' || n.indexOf('_ga_') === 0 || n === '_gid' || n.indexOf('_gat') === 0; });
    var parts = location.hostname.split('.'), domains = [''];
    for (var i = 0; i < parts.length - 1; i++) domains.push('.' + parts.slice(i).join('.'));
    names.forEach(function (n) {
      domains.forEach(function (d) {
        document.cookie = n + '=; Max-Age=0; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }

  function apply(on) {
    granted = on;
    if (on) { load(); return; }
    window['ga-disable-' + id] = true;
    if (loaded) gtag('consent', 'update', { analytics_storage: 'denied' });
    deleteGaCookies();
  }

  var lastFocus = null;
  function showBanner() {
    if (!banner) return;
    lastFocus = document.activeElement;
    banner.hidden = false;
    var first = banner.querySelector('[data-consent-choice]');
    if (first && lastFocus && lastFocus.closest && lastFocus.closest('[data-consent-open]')) first.focus();
  }
  function hideBanner() {
    if (!banner) return;
    banner.hidden = true;
    if (lastFocus && lastFocus.focus && document.contains(lastFocus)) lastFocus.focus();
  }

  if (banner) {
    Array.prototype.forEach.call(banner.querySelectorAll('[data-consent-choice]'), function (b) {
      b.addEventListener('click', function () {
        var on = b.getAttribute('data-consent-choice') === 'grant';
        saveChoice(on); apply(on); hideBanner();
      });
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-consent-open]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function (e) { e.preventDefault(); showBanner(); });
  });

  var choice = readChoice();
  if (choice === null && navigator.globalPrivacyControl === true) choice = false;
  if (choice === null) showBanner(); else apply(choice);

  // ---- download tracking ----
  var EXT = /\.(exe|msi|pkg|dmg|appimage|zip|tar\.gz|tgz|deb|rpm|nupkg|whl|gguf|onnx|safetensors|slm)$/i;
  function classify(href) {
    var u;
    try { u = new URL(href, location.href); } catch (e) { return null; }
    var url = u.href.split('#')[0], path = u.pathname, file = decodeURIComponent(path.split('/').pop() || '');
    var ext = (file.match(/\.(tar\.gz|[a-z0-9]+)$/i) || [, ''])[1].toLowerCase();
    if (dlBase && url.indexOf(dlBase + '/') === 0) {
      var m = file.match(/^SharplightStudio-((?:win|osx|linux)-(?:x64|arm64))-(stable|unstable)(?:-(Setup|Portable))?\./);
      return {
        download_type: 'studio', file_name: file, file_extension: ext,
        platform: m ? m[1] : '', channel: m ? m[2] : '',
        package_kind: m ? (m[3] === 'Portable' ? 'portable' : 'installer') : ''
      };
    }
    var h = u.hostname.replace(/^www\./, '');
    if (h === 'github.com' && /\/releases(\/|$)/.test(path))
      return { download_type: 'github_release', file_name: /\/releases\/download\//.test(path) ? file : '', file_extension: /\/releases\/download\//.test(path) ? ext : '' };
    if (h === 'nuget.org' && /^\/packages\//i.test(path)) return { download_type: 'nuget', file_name: path.split('/')[2] || '', file_extension: '' };
    if (h === 'pypi.org' && /^\/project\//.test(path)) return { download_type: 'pypi', file_name: path.split('/')[2] || '', file_extension: '' };
    if (h === 'npmjs.com' && /^\/package\//.test(path)) return { download_type: 'npm', file_name: path.replace(/^\/package\//, ''), file_extension: '' };
    if (h === 'crates.io' && /^\/crates\//.test(path)) return { download_type: 'crates', file_name: path.split('/')[2] || '', file_extension: '' };
    if (h === 'huggingface.co') return { download_type: 'model', file_name: path.replace(/^\//, ''), file_extension: EXT.test(file) ? ext : '' };
    if (EXT.test(file)) return { download_type: 'file', file_name: file, file_extension: ext };
    return null;
  }
  function placement(a) {
    if (a.closest('[data-dl-compact]')) return 'download_button';
    if (a.closest('[data-dl-button]')) return 'download_page_button';
    if (a.closest('.dl-matrix')) return 'download_page_table';
    if (a.closest('.site-header')) return 'header';
    if (a.closest('.site-footer')) return 'footer';
    return 'content';
  }
  var lastSent = { href: '', t: 0 };
  function onLink(e) {
    if (!granted || !window.gtag) return;
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    if (e.type === 'auxclick' && e.button !== 1) return;
    var info = classify(a.href);
    if (!info) return;
    var now = Date.now();
    if (lastSent.href === a.href && now - lastSent.t < 1000) return;
    lastSent = { href: a.href, t: now };
    info.link_url = a.href;
    info.link_text = (a.textContent || '').trim().slice(0, 100);
    info.placement = placement(a);
    info.transport_type = 'beacon';
    window.gtag('event', 'sharplight_download', info);
  }
  document.addEventListener('click', onLink, true);
  document.addEventListener('auxclick', onLink, true);

  // copying an install command (copy buttons of site.js)
  var INSTALL = /(dotnet (add [^\n]*package|tool install|new install)|Install-Package|<PackageReference|pip3? install|uv (add|pip install)|npm (i|install)|pnpm add|yarn add|bun add|cargo (add|install)|brew install|winget install|apt(-get)? install|dnf install|vcpkg install|curl [^\n]*download\.sharplight\.dev)[^\n]*/;
  document.addEventListener('click', function (e) {
    if (!granted || !window.gtag) return;
    var b = e.target && e.target.closest ? e.target.closest('.copy-btn') : null;
    if (!b) return;
    var pre = b.parentNode && b.parentNode.querySelector('pre');
    var m = pre && (pre.innerText || pre.textContent || '').match(INSTALL);
    if (!m) return;
    window.gtag('event', 'sharplight_install_copy', { command: m[0].trim().slice(0, 100) });
  }, true);
})();
