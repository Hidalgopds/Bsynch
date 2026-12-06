/* "First steps" card for a new company's Manager (Settings, 2026-12-06).
   Shown on the Contractor screens until every step is done or the Manager hides it. Each step is checked
   by the server against the company's real data (/api/onboarding/<company>), so it ticks itself.
   Loaded by contractor-scope.js; needs window.CT.company. */
(function () {
  if (window.__bsOnboarding) return;
  window.__bsOnboarding = true;
  var company = (window.CT && CT.company) || '';  // contractor-scope.js already knows the company of this screen
  if (!company || location.pathname === '/contractor-hub') return;

  var es = /^es\b/i.test(navigator.language || '');
  var T = es ? {
    title: 'Primeros pasos en BSynch', sub: 'Haz estos pasos y tu empresa queda lista para trabajar.',
    of: 'de', hide: 'Ocultar', open: 'Ver pasos', close: 'Cerrar', trial: function (d) { return 'Te quedan ' + d + ' días de prueba gratis.'; },
    go: 'Hacerlo', done: 'Listo',
    steps: {profile: ['Datos de tu empresa', 'Logo, teléfono y dirección: salen en tus estimados y facturas.'],
            client: ['Agrega tu primer cliente', 'Nombre, teléfono y correo, para no volver a escribirlos.'],
            estimate: ['Manda tu primer estimado', 'Tu cliente lo acepta en línea con un clic.'],
            job: ['Crea tu primera orden de trabajo', 'Ponla en el calendario y asígnala a tu técnico.'],
            invoice: ['Haz tu primera factura', 'Sale de la orden terminada y le avisa al cliente.'],
            team: ['Invita a tu equipo', 'Cada técnico con su propio acceso desde el teléfono.']},
    confirmHide: '¿Ocultar los primeros pasos? Puedes seguir usando todo normalmente.'
  } : {
    title: 'First steps in BSynch', sub: 'Do these and your company is ready to work.',
    of: 'of', hide: 'Hide', open: 'Show steps', close: 'Close', trial: function (d) { return d + ' days left in your free trial.'; },
    go: 'Do it', done: 'Done',
    steps: {profile: ['Your company details', 'Logo, phone and address: they show on your estimates and invoices.'],
            client: ['Add your first client', 'Name, phone and email, so you never type them again.'],
            estimate: ['Send your first estimate', 'Your client accepts it online with one click.'],
            job: ['Create your first work order', 'Put it on the calendar and assign it to your tech.'],
            invoice: ['Make your first invoice', 'It comes from the finished job and lets the client know.'],
            team: ['Invite your team', 'Each tech gets their own access from their phone.']},
    confirmHide: 'Hide the first steps? You can keep using everything as usual.'
  };

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
  var KEY = 'bsOnbOpen_' + company;
  function isOpen(d) {
    try { var v = sessionStorage.getItem(KEY); if (v) return v === '1'; } catch (e) {}
    return d.done < 2;  // open the first times; later a slim bar that opens on tap
  }

  function render(d) {
    var old = document.getElementById('bs-onb'); if (old) old.remove();
    if (!d || !d.ok || !d.show) return;
    if (!document.getElementById('bs-onb-css')) {
      var css = document.createElement('style'); css.id = 'bs-onb-css';
      css.textContent =
        '#bs-onb{max-width:980px;margin:12px auto 0;padding:0 14px;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}' +
        '#bs-onb .box{background:#fff;border:1px solid #8fcfc2;border-radius:14px;padding:14px 16px;box-shadow:0 1px 3px rgba(15,23,42,.06);color:#0f172a}' +
        '#bs-onb .top{display:flex;align-items:center;gap:10px;flex-wrap:wrap}' +
        '#bs-onb .top b{font-size:15px}' +
        '#bs-onb .bar{flex:1;min-width:120px;height:8px;background:#e2e8f0;border-radius:6px;overflow:hidden}' +
        '#bs-onb .bar i{display:block;height:100%;background:#0f766e;border-radius:6px}' +
        '#bs-onb .cnt{font-size:12px;font-weight:700;color:#0f766e;white-space:nowrap}' +
        '#bs-onb button.lnk{background:none;border:0;color:#0f766e;font:700 12px inherit;cursor:pointer;padding:4px 6px}' +
        '#bs-onb .sub{font-size:13px;color:#566275;margin:6px 0 10px}' +
        '#bs-onb ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:8px}' +
        '#bs-onb li{display:flex;gap:10px;align-items:flex-start;border:1px solid #e2e8f0;border-radius:10px;padding:10px}' +
        '#bs-onb li.ok{background:#f0fdfa;border-color:#ccfbf1}' +
        '#bs-onb .ck{width:22px;height:22px;border-radius:50%;border:2px solid #94a3b8;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:12px;color:#fff}' +
        '#bs-onb li.ok .ck{background:#0f766e;border-color:#0f766e}' +
        '#bs-onb li div{flex:1;min-width:0}' +
        '#bs-onb li strong{display:block;font-size:13.5px}' +
        '#bs-onb li small{display:block;font-size:12px;color:#566275;margin-top:2px;line-height:1.4}' +
        '#bs-onb li a{font-size:12px;font-weight:700;color:#fff;background:#0f766e;border-radius:8px;padding:6px 10px;text-decoration:none;white-space:nowrap;align-self:center}' +
        '#bs-onb li.ok a{display:none}' +
        '@media print{#bs-onb{display:none!important}}';
      document.head.appendChild(css);
    }
    var open = isOpen(d), pct = Math.round(100 * d.done / d.total);
    var wrap = document.createElement('section');
    wrap.id = 'bs-onb'; wrap.setAttribute('aria-label', T.title);
    var html = '<div class="box"><div class="top"><b>&#128640; ' + esc(T.title) + '</b>' +
      '<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + d.total + '" aria-valuenow="' + d.done + '"><i style="width:' + pct + '%"></i></div>' +
      '<span class="cnt">' + d.done + ' ' + T.of + ' ' + d.total + '</span>' +
      '<button type="button" class="lnk" data-act="toggle" aria-expanded="' + open + '">' + (open ? T.close : T.open) + '</button>' +
      '<button type="button" class="lnk" data-act="hide">' + T.hide + '</button></div>';
    if (open) {
      html += '<p class="sub">' + esc(T.sub) + (d.trial_days_left != null ? ' ' + esc(T.trial(d.trial_days_left)) : '') + '</p><ol>' +
        d.steps.map(function (s) {
          var t = T.steps[s.key] || [s.key, ''];
          return '<li class="' + (s.done ? 'ok' : '') + '"><span class="ck" aria-hidden="true">' + (s.done ? '&#10003;' : '') + '</span>' +
            '<div><strong>' + esc(t[0]) + (s.done ? ' · ' + T.done : '') + '</strong><small>' + esc(t[1]) + '</small></div>' +
            '<a href="' + esc(s.href) + '">' + T.go + '</a></li>';
        }).join('') + '</ol>';
    }
    wrap.innerHTML = html + '</div>';
    var anchor = document.querySelector('.ct-sup') || document.querySelector('.ct-hubs') || document.querySelector('header');
    if (anchor) anchor.insertAdjacentElement('afterend', wrap); else document.body.insertBefore(wrap, document.body.firstChild);
    wrap.onclick = function (e) {
      var b = e.target.closest('[data-act]'); if (!b) return;
      if (b.dataset.act === 'toggle') { try { sessionStorage.setItem(KEY, open ? '0' : '1'); } catch (x) {} render(d); }
      if (b.dataset.act === 'hide' && confirm(T.confirmHide)) {
        fetch('/api/contractor/' + encodeURIComponent(company) + '/onboarding', {method: 'POST', credentials: 'same-origin',
          headers: {'Content-Type': 'application/json'}, body: JSON.stringify({hide: true})}).then(function () { wrap.remove(); });
      }
    };
  }

  function load() {
    fetch('/api/contractor/' + encodeURIComponent(company) + '/onboarding', {credentials: 'same-origin'})
      .then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
        render(d);
        // The hub bar may arrive later and sit above the card: keep the card right under it
        setTimeout(function () {
          var c = document.getElementById('bs-onb'), nav = document.querySelector('.ct-hubs');
          if (c && nav && nav.compareDocumentPosition(c) & Node.DOCUMENT_POSITION_PRECEDING) nav.insertAdjacentElement('afterend', c);
        }, 1200);
      }).catch(function () {});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load); else load();
})();
