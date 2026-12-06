(function () {
  function ls(k) { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function ss(k, v) { try { if (v === undefined) return sessionStorage.getItem(k) || ''; sessionStorage.setItem(k, v); } catch (e) { return ''; } }

  var user = ls('bsynchAuth') || ls('mbrName') || ls('companyUser');
  var role = (ls('bsynchRole') || ls('mbrRole')).toLowerCase();
  var fromUrl = (new URLSearchParams(location.search).get('company') || '').toLowerCase();
  // /contractor/<company>/... : any company id, except the module's own pages (kept in step with _RESERVED_SLUGS in app.py)
  var NOT_CO = ['workorders', 'projects', 'platform', 'agreement', 'account', 'dictate', 'invoice', 'estimate', 'dashboard', 'manifest'];
  function coInPath(p) {
    var m = p.match(/^\/contractor\/([a-z][a-z0-9-]{1,29})(?=\/|$)/);
    return m && NOT_CO.indexOf(m[1]) < 0 ? m[1] : '';
  }
  var fromPath = coInPath(location.pathname);
  var company = fromPath || fromUrl || ss('contractorCompany');
  if (company) { ss('contractorCompany', company); try { localStorage.setItem('ctLastCompany', company); } catch (e) {} }
  var here = location.pathname + location.search;

  window.CT = { user: user, role: role, company: company };

  if (!user) {
    location.replace('/login?next=' + encodeURIComponent(here));
    return;
  }

  // Who is calling comes from the signed session cookie. If it is missing or expired,
  // go back to sign in; if the company requires two-step verification, set it up first.
  var leaving = false;
  function toLogin() {
    if (leaving) return; leaving = true;
    try { localStorage.removeItem('bsynchAuth'); sessionStorage.removeItem('ctAuth'); } catch (e) {}
    location.replace('/login?next=' + encodeURIComponent(here));
  }
  function toTwoFactor() {
    if (leaving || location.pathname === '/contractor/account') return; leaving = true;
    location.replace('/contractor/account?setup2fa=1');
  }
  // Trial over and no payment: the company can still read everything, but edits need billing
  function billingBanner(url) {
    if (document.getElementById('ctBilling')) return;
    var b = document.createElement('div');
    b.id = 'ctBilling'; b.setAttribute('role', 'alert');
    b.style.cssText = 'position:sticky;top:0;z-index:999;background:#fef3c7;color:#78350f;border-bottom:1px solid #fcd34d;padding:10px 14px;font:600 14px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;text-align:center;';
    b.innerHTML = 'Your free trial ended. You can still see everything; to keep editing, ';
    var a = document.createElement('a');
    a.href = /^\/billing\?company=[a-z0-9-]+$/.test(url || '') ? url : '/billing';
    a.textContent = 'add a payment method';
    a.style.cssText = 'color:#0f766e;font-weight:800;';
    b.appendChild(a);
    document.body.insertBefore(b, document.body.firstChild);
  }
  var origFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    var url = typeof input === 'string' ? input : (input && input.url) || '';
    var mine = url.indexOf('/api/contractor') === 0;
    if (mine) {
      init = init || {};
      var h = new Headers(init.headers || {});
      if (company) h.set('X-Contractor-Company', company);
      init.headers = h;
      init.credentials = 'same-origin';
    }
    var p = origFetch(input, init);
    if (!mine) return p;
    return p.then(function (r) {
      if (r.status === 401) toLogin();
      else if (r.status === 402) r.clone().json().then(function (d) { billingBanner(d && d.billing_url); }).catch(function () {});
      else if (r.status === 403) r.clone().json().then(function (d) { if (d && d.error === '2fa_setup_required') toTwoFactor(); }).catch(function () {});
      return r;
    });
  };
  if (ss('ctAuth') !== user) {
    origFetch('/api/auth/whoami', {credentials: 'same-origin'}).then(function (r) { return r.json().then(function (d) { return [r.status, d]; }); })
      .then(function (x) {
        if (x[0] === 401 || !x[1].ok) { toLogin(); return; }
        if (x[1].name !== user) { try { localStorage.setItem('bsynchAuth', x[1].name); } catch (e) {} }
        if (x[1].needs_2fa_setup) toTwoFactor(); else ss('ctAuth', x[1].name);
      }).catch(function () {});
  }

  // Everyone must sign the confidentiality / data-use agreement before using the module.
  if (!window.CT_SKIP_AGREEMENT && ss('ctAgreementOk') !== user) {
    window.fetch('/api/contractor/agreement').then(function (r) { return r.json(); }).then(function (a) {
      if (a.ok && a.signed) { ss('ctAgreementOk', user); return; }
      if (a.ok) location.replace('/contractor/agreement?next=' + encodeURIComponent(here));
    }).catch(function () {});
  }

  // Location: only while the app is open and visible. Nothing runs in the background.
  var LOC_EVERY = 5 * 60 * 1000, locTimer = null, lastSent = 0;
  function sampleLocation() {
    if (document.visibilityState !== 'visible' || !navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(function (p) {
      CT.lastPos = {lat: p.coords.latitude, lng: p.coords.longitude, accuracy: p.coords.accuracy, at: Date.now()};
      if (Date.now() - lastSent < 60 * 1000) return;
      lastSent = Date.now();
      window.fetch('/api/contractor/location', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({lat: CT.lastPos.lat, lng: CT.lastPos.lng, accuracy: CT.lastPos.accuracy, page: location.pathname})}).catch(function () {});
    }, function () {}, {enableHighAccuracy: false, timeout: 20000, maximumAge: 2 * 60 * 1000});
  }
  function startLocation() {
    if (locTimer || document.visibilityState !== 'visible') return;
    sampleLocation();
    locTimer = setInterval(sampleLocation, LOC_EVERY);
  }
  function stopLocation() { if (locTimer) { clearInterval(locTimer); locTimer = null; } }
  CT.startLocation = startLocation;
  function locationAllowed(cb) {
    if (navigator.permissions && navigator.permissions.query) {
      navigator.permissions.query({name: 'geolocation'}).then(function (st) { cb(st.state === 'granted'); }).catch(function () { cb(ls('ctLocOk') === '1'); });
    } else cb(ls('ctLocOk') === '1');
  }
  if (!window.CT_SKIP_AGREEMENT && navigator.geolocation) {
    locationAllowed(function (ok) {
      if (!ok) return;
      startLocation();
      document.addEventListener('visibilitychange', function () {
        if (document.visibilityState === 'visible') startLocation(); else stopLocation();
      });
      window.addEventListener('pagehide', stopLocation);
    });
  }

  // Installable app (PWA)
  if (!window.CT_NO_MANIFEST) {
    // Each company installs as its own app, with its own name and logo
    var mf = document.createElement('link');
    mf.rel = 'manifest'; mf.href = company ? '/contractor/' + company + '/manifest.webmanifest' : '/contractor/manifest.webmanifest';
    document.head.appendChild(mf);
    if (company) {
      var ai = document.createElement('link');
      ai.rel = 'apple-touch-icon'; ai.href = '/contractor/' + company + '/icon-180.png';
      document.head.appendChild(ai);
      var at = document.createElement('meta');
      at.name = 'apple-mobile-web-app-title'; at.content = company.charAt(0).toUpperCase() + company.slice(1);
      document.head.appendChild(at);
    }
  }
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(function () {});
  var deferredInstall = null;
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); deferredInstall = e;
    document.dispatchEvent(new Event('ct-installable'));
  });
  CT.isInstalled = function () {
    return window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  };
  CT.isIOS = function () { return /iphone|ipad|ipod/i.test(navigator.userAgent); };
  CT.canPromptInstall = function () { return !!deferredInstall; };
  CT.install = function () {
    if (!deferredInstall) return Promise.resolve(false);
    deferredInstall.prompt();
    return deferredInstall.userChoice.then(function (c) { deferredInstall = null; return c.outcome === 'accepted'; });
  };

  function addNavArrows() {
    var header = document.querySelector('header');
    if (!header || header.querySelector('.ct-nav')) return;
    var style = document.createElement('style');
    style.textContent = '.ct-nav{display:flex;gap:4px;flex-shrink:0}' +
      '.ct-nav button{width:32px;height:32px;border-radius:8px;border:1px solid rgba(148,163,184,.35);background:transparent;color:inherit;font-size:16px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
      '.ct-nav button:hover{border-color:#0f766e;color:#0f766e}' +
      '.ct-acct{width:32px;height:32px;border-radius:50%;border:1px solid rgba(148,163,184,.35);display:flex;align-items:center;justify-content:center;text-decoration:none;color:inherit;font-size:15px;flex-shrink:0}' +
      '.ct-acct:hover{border-color:#0f766e}' +
      // Phones: the title shrinks instead of pushing the page sideways; Home in the hub bar replaces the company button
      '@media(max-width:520px){header .hdr-title{min-width:0;flex:1 1 auto;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}header .hdr-right .btn-back{display:none}}';
    document.head.appendChild(style);
    var nav = document.createElement('div');
    nav.className = 'ct-nav';
    nav.innerHTML = '<button type="button" aria-label="Back" title="Back">&#8592;</button>' +
                    '<button type="button" aria-label="Forward" title="Forward">&#8594;</button>';
    nav.children[0].onclick = function () { history.back(); };
    nav.children[1].onclick = function () { history.forward(); };
    var badge = header.querySelector('.logo-badge');
    if (badge) badge.insertAdjacentElement('afterend', nav); else header.insertBefore(nav, header.firstChild);
    // The "B" logo goes to the start screen (Settings, 2026-11-22)
    if (badge && badge.textContent.trim() === 'B' && !badge.querySelector('img')) {
      // The real BSynch mark instead of the provisional "B" (a company's own logo still replaces it in loadBrand)
      badge.textContent = ''; badge.style.background = '#fff'; badge.style.padding = '2px'; badge.style.overflow = 'hidden';
      var mk = document.createElement('img');
      mk.src = '/static/img/bsynch-mark.png'; mk.alt = 'BSynch';
      mk.style.cssText = 'width:100%;height:100%;object-fit:contain;display:block';
      badge.appendChild(mk);
    }
    if (badge && !badge.closest('a')) {
      badge.style.cursor = 'pointer'; badge.title = 'Home';
      badge.setAttribute('role', 'link'); badge.setAttribute('tabindex', '0'); badge.setAttribute('aria-label', 'Home');
      badge.addEventListener('click', function () { location.href = '/home'; });
      badge.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); location.href = '/home'; } });
    }
    if (location.pathname !== '/contractor/account') {
      var acct = document.createElement('a');
      acct.className = 'ct-acct'; acct.href = '/contractor/account'; acct.title = 'My account';
      acct.setAttribute('aria-label', 'My account'); acct.innerHTML = '&#128100;';
      var right = header.querySelector('.hdr-right');
      if (right) right.insertBefore(acct, right.firstChild); else header.appendChild(acct);
    }
  }

  // Hub icons under the header, only the ones this person can open
  var HUBS = [
    ['home', '&#127968;', 'Home', function (c) { return '/contractor/' + c; }, null],
    ['workorders', '&#128203;', 'Work orders', function (c) { return '/contractor/workorders?company=' + c; }, 'workorders'],
    ['calendar', '&#128197;', 'Calendar', function (c) { return '/contractor/' + c + '/calendar'; }, 'calendar'],
    ['expenses', '&#129534;', 'Expenses', function (c) { return '/contractor/' + c + '/expenses'; }, 'expenses'],
    ['estimates', '&#128221;', 'Estimates', function (c) { return '/contractor/' + c + '/estimates'; }, 'estimates'],
    ['invoicing', '&#128181;', 'Invoicing', function (c) { return '/contractor/' + c + '/invoicing'; }, 'invoicing'],
    ['dashboard', '&#128202;', 'Dashboard', function (c) { return '/contractor/dashboard?company=' + c; }, 'dashboard'],
    ['contacts', '&#128101;', 'Contacts', function (c) { return '/contractor/' + c + '/contacts'; }, 'contacts'],
    ['mail', '&#128236;', 'Mail room', function (c) { return '/contractor/' + c + '/mail'; }, 'mailroom'],
    ['settings', '&#9881;&#65039;', 'Settings', function (c) { return '/contractor/' + c + '/settings'; }, 'company_settings'],
    ['admin', '&#128272;', 'Admin', function (c) { return '/contractor/' + c + '/admin'; }, '__admin'],
    ['billing', '&#128179;', 'Billing', function (c) { return '/billing?company=' + c; }, '__billing']
  ];
  function activeHub() {
    var p = location.pathname;
    if (/^\/contractor\/(workorders|projects)$/.test(p) || /^\/contractor\/invoice\//.test(p)) return /invoice\//.test(p) ? 'invoicing' : 'workorders';
    if (p === '/contractor/dashboard') return 'dashboard';
    if (/^\/contractor\/estimate\//.test(p)) return 'estimates';
    if (!coInPath(p)) return '';
    var m = p.match(/^\/contractor\/[a-z0-9-]+(?:\/(\w+))?$/);
    return m ? (m[1] || 'home') : '';
  }
  function renderHubNav(me) {
    if (!company || document.querySelector('.ct-hubs')) return;
    var acc = (me.access || {})[company];
    if (!acc) return;
    var perms = acc.permissions || {}, member = me.member_only, active = activeHub();
    var list = HUBS.filter(function (h) {
      if (member) return ['home', 'workorders', 'calendar', 'expenses'].indexOf(h[0]) >= 0;
      if (h[4] === '__admin') return acc.is_admin;
      if (h[4] === '__billing') return !!acc.billing;
      return !h[4] || perms[h[4]];
    });
    var style = document.createElement('style');
    style.textContent = '.ct-hubs{display:flex;gap:4px;overflow-x:auto;padding:6px 12px;background:#fff;border-bottom:1px solid #e2e8f0;scrollbar-width:none;justify-content:center;}' +
      '.ct-hubs::-webkit-scrollbar{display:none}' +
      '.ct-hubs a{display:flex;flex-direction:column;align-items:center;gap:1px;min-width:66px;padding:5px 8px;border-radius:10px;text-decoration:none;color:#475569;font:600 11px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;white-space:nowrap;flex-shrink:0;}' +
      '.ct-hubs a span{font-size:19px;line-height:1.2;}' +
      '.ct-hubs a:hover{background:#f1f5f9;color:#0f172a;}' +
      '.ct-hubs a.on{background:#e3f3ef;color:#115e59;}' +
      '@media(max-width:700px){.ct-hubs{justify-content:flex-start;}}' +
      '@media print{.ct-hubs{display:none !important;}}';
    document.head.appendChild(style);
    var nav = document.createElement('nav');
    nav.className = 'ct-hubs'; nav.setAttribute('aria-label', 'Hubs');
    nav.innerHTML = list.map(function (h) {
      return '<a href="' + h[3](company) + '"' + (h[0] === active ? ' class="on" aria-current="page"' : '') + '><span aria-hidden="true">' + h[1] + '</span>' + h[2] + '</a>';
    }).join('');
    var header = document.querySelector('header');
    if (header) header.insertAdjacentElement('afterend', nav);
    var until = me.is_super && (me.support_until || {})[company];
    var oldSup = document.querySelector('.ct-sup'); if (oldSup) oldSup.remove();
    if (until) {
      // A platform admin inside a company's data: say so, and that the Manager sees it
      var sup = document.createElement('div');
      sup.className = 'ct-sup';
      sup.style.cssText = 'background:#fef3c7;color:#78350f;border-bottom:1px solid #fcd34d;padding:7px 14px;font:600 12.5px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;text-align:center;';
      sup.textContent = '\uD83D\uDEE1\uFE0F Support access from ' + acc.name + ' until ' + new Date(until).toLocaleString() + '. The Manager sees each time you use it.';
      nav.insertAdjacentElement('afterend', sup);
    }
    var on = nav.querySelector('.on');
    if (on && on.scrollIntoView) on.scrollIntoView({block: 'nearest', inline: 'center'});
  }
  function loadHubNav() {
    if (!company || window.CT_SKIP_AGREEMENT || location.pathname === '/contractor-hub') return;
    var key = 'ctMe_' + user, cached = ss(key);
    if (cached) { try { renderHubNav(JSON.parse(cached)); } catch (e) {} }
    window.fetch('/api/contractor/me').then(function (r) { return r.json(); }).then(function (me) {
      var fresh = JSON.stringify(me);
      ss(key, fresh);
      if (cached === fresh) return;
      // Access changed (other company, new role): rebuild the bar, and leave a company no longer allowed
      var old = document.querySelector('.ct-hubs'); if (old) old.remove();
      if (company && me.access && !me.access[company] && location.pathname !== '/contractor/account') { location.replace('/contractor-hub'); return; }
      renderHubNav(me);
    }).catch(function () {});
  }

  function applyBrand(b) {
    if (!b || !b.ok) return;
    var hex = /^#[0-9a-fA-F]{6}$/;
    var primary = hex.test(b.primary || '') ? b.primary : '#0d1b36';
    var accent = hex.test(b.accent || '') ? b.accent : '#e8a317';
    var css = document.createElement('style');
    css.textContent = 'html[data-theme] header{background:' + primary + ' !important;border-bottom:3px solid ' + accent + ' !important;}' +
      '.ct-logo{height:36px;max-width:120px;padding:3px 8px;border-radius:9px;background:#fff;display:flex;align-items:center;flex-shrink:0;}' +
      '.ct-logo img{max-height:30px;max-width:104px;object-fit:contain;display:block;}';
    document.head.appendChild(css);
    var logoOk = /^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+\/=]+$/.test(b.logo || '') || /^\/static\/brand\/[\w.-]+\.(png|jpg|webp)$/.test(b.logo || '');
    var badge = document.querySelector('header .logo-badge');
    if (badge && logoOk) {
      var box = document.createElement('div');
      box.className = 'ct-logo';
      var img = document.createElement('img');
      img.src = b.logo; img.alt = b.name || '';
      box.appendChild(img);
      badge.replaceWith(box);
    }
  }
  function loadBrand() {
    if (!company) return;
    var key = 'ctBrand_' + company, cached = ss(key);
    if (cached) { try { applyBrand(JSON.parse(cached)); return; } catch (e) {} }
    window.fetch('/api/contractor/' + company + '/brand').then(function (r) { return r.json(); }).then(function (b) {
      if (b.ok) ss(key, JSON.stringify(b));
      applyBrand(b);
    }).catch(function () {});
  }

  document.addEventListener('DOMContentLoaded', function () {
    addNavArrows();
    // Left hub bar for platform admins (Settings; the server decides who gets it)
    if (!document.querySelector('script[src="/static/admin-rail.js"]')) {
      var ar = document.createElement('script'); ar.src = '/static/admin-rail.js';
      document.head.appendChild(ar);
    }
    loadBrand();
    loadHubNav();
    // First-steps card for a new company's Manager (Settings; the server decides who sees it)
    if (company && !window.CT_SKIP_AGREEMENT && !document.querySelector('script[src="/static/onboarding.js"]')) {
      var ob = document.createElement('script'); ob.src = '/static/onboarding.js';
      document.head.appendChild(ob);
    }
    if (!company) return;
    var title = document.querySelector('.hdr-title');
    if (title && !document.body.hasAttribute('data-ct-hub')) {
      title.textContent += ' · ' + company.charAt(0).toUpperCase() + company.slice(1);
    }
    document.querySelectorAll('a[href]').forEach(function (a) {
      var href = a.getAttribute('href');
      if (href === '/contractor-hub' && !document.body.hasAttribute('data-ct-hub')) {
        a.setAttribute('href', '/contractor/' + company);
      } else if (/^\/contractor\/(projects|dashboard|workorders)$/.test(href)) {
        a.setAttribute('href', href + '?company=' + company);
      }
    });
  });
})();
