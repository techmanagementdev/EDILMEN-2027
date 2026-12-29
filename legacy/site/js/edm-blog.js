/* EdilMen · blog «Come non farti fregare» (29/12/2026)
   - barra di avanzamento nella pagina di una risposta
   - filtri per argomento e ricerca nell'elenco
   - modulo «Fai la tua domanda»: arriva in area admin come richiesta di informazioni, tramite /api/lead (vedi lead.mjs)
   - origine della richiesta come nel resto del sito (utm, ?z= ?c= ?da=, pagina di ingresso) in sessionStorage «em_orig»
   - anteprima delle bozze scritte dall'area admin: /blog?a=<indirizzo>&anteprima=1 (dati in blog.js) */
(function () {
'use strict';
var $ = function (s, r) { return (r || document).querySelector(s); };
var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
var WA = '393929979051';
var GUIDA = document.body.getAttribute('data-guida') || 'G-blog';

/* origine: la stessa regola della pagina iniziale */
var ORIG = (function () {
  var o = {};
  try { o = JSON.parse(sessionStorage.getItem('em_orig') || 'null') || {}; } catch (e) {}
  try {
    var q = new URLSearchParams(location.search), n = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'z', 'c', 'da'].forEach(function (k) { var v = q.get(k); if (v) n[k] = v.slice(0, 80); });
    if (Object.keys(n).length || !o.ingresso) {
      for (var k in n) o[k] = n[k];
      o.ingresso = o.ingresso || location.pathname; o.referrer = o.referrer || document.referrer || '';
      sessionStorage.setItem('em_orig', JSON.stringify(o));
    }
  } catch (e) {}
  return o;
})();
function track(n, p) { try { if (typeof window.gtag === 'function') window.gtag('event', n, p || {}); } catch (e) {} }

/* barra di avanzamento */
var bar = $('.bl-prog i'), art = $('.bl-art');
if (bar && art) {
  var busy = false;
  var upd = function () {
    busy = false;
    var r = art.getBoundingClientRect(), tot = r.height - window.innerHeight;
    bar.style.width = (tot > 0 ? Math.max(0, Math.min(1, -r.top / tot)) * 100 : 0) + '%';
  };
  window.addEventListener('scroll', function () { if (!busy) { busy = true; requestAnimationFrame(upd); } }, { passive: true });
  window.addEventListener('resize', upd); upd();
}

/* indice della risposta: aperto su schermi larghi, chiuso sul telefono */
var toc = $('.bl-toc');
if (toc && window.matchMedia('(min-width:700px)').matches) toc.open = true;

/* clic su WhatsApp e sul calcolatore: si contano solo se le statistiche sono accettate */
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[data-wa]');
  if (a) track('contatto_whatsapp', { pagina: GUIDA, dove: a.getAttribute('data-wa') || '' });
  var c = e.target.closest && e.target.closest('[data-calc]');
  if (c) track('apri_calcolatore', { pagina: GUIDA, dove: c.getAttribute('data-calc') || '' });
});

/* elenco: argomenti e ricerca */
var grid = $('#blGrid');
if (grid) {
  var cat = '', cerca = $('#blCerca'), conta = $('#blConta'), vuoto = $('#blVuoto'), cards = $$('.bl-card', grid);
  var norm = function (s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
  cards.forEach(function (c) { c._t = norm(c.getAttribute('data-t')); });
  var applica = function () {
    var w = norm(cerca && cerca.value).split(/\s+/).filter(Boolean), n = 0;
    cards.forEach(function (c) {
      var ok = (!cat || c.getAttribute('data-cat') === cat) && w.every(function (x) { return c._t.indexOf(x) > -1; });
      c.hidden = !ok; if (ok) n++;
    });
    if (conta) conta.textContent = n === 1 ? '1 risposta' : n + ' risposte';
    if (vuoto) vuoto.hidden = n > 0;
  };
  $$('.bl-chip').forEach(function (b) {
    b.addEventListener('click', function () {
      cat = b.getAttribute('data-cat') || '';
      $$('.bl-chip').forEach(function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      applica();
    });
  });
  if (cerca) cerca.addEventListener('input', applica);
  /* la lente nella testata della chat apre il campo di ricerca; richiudendola la ricerca si azzera */
  var lente = $('#blLente'), casella = $('#blCercaBox');
  if (lente && casella && cerca) {
    lente.hidden = false;
    lente.addEventListener('click', function () {
      var apri = casella.hidden;
      casella.hidden = !apri; lente.setAttribute('aria-expanded', apri ? 'true' : 'false');
      if (apri) cerca.focus(); else if (cerca.value) { cerca.value = ''; applica(); }
    });
  }
}

/* fai la tua domanda */
/* modalità rapida: «Scopri di più» apre i dettagli; un link a un titolo interno li apre da solo */
var piu = $('#dettagli');
if (piu) {
  var apriDettagli = function () {
    var id = ''; try { id = decodeURIComponent(location.hash.slice(1)); } catch (x) {}
    var el = id && document.getElementById(id);
    if (el && piu.contains(el) && !piu.open) { piu.open = true; el.scrollIntoView(); }
  };
  window.addEventListener('hashchange', apriDettagli); apriDettagli();
  piu.addEventListener('toggle', function () { if (piu.open) track('apri_dettagli', { pagina: GUIDA }); });
}

var form = $('#blForm');
if (form) {
  var err = $('#blErr'), ok = $('#blOk'), btn = $('button[type=submit]', form);
  var errore = function (msg, html) { err.hidden = false; if (html) err.innerHTML = msg; else err.textContent = msg; };
  form.addEventListener('submit', function (e) {
    e.preventDefault(); err.hidden = true;
    var f = form.elements, testo = f.testo.value.trim(), nome = f.nome.value.trim(), tel = f.telefono.value.trim(), cifre = tel.replace(/\D/g, '');
    if (testo.length < 12) { errore('Scrivi la tua domanda.'); f.testo.focus(); return; }
    if (cifre.length < 8 || cifre.length > 15) { errore('Scrivi il tuo numero WhatsApp: ci serve per risponderti.'); f.telefono.focus(); return; }
    var nm = nome.split(/\s+/).filter(Boolean);
    var dati = {
      tipo: 'procedura', nome: nm[0] || 'Lettore del blog', cognome: nm.slice(1).join(' '), telefono: tel, email: '', canale_contatto: 'whatsapp', comune: '', regione: '',
      lavoro: { origine: 'sito-2027', richiesta: 'informazioni', inizio: '', descrizione: 'Domanda dal blog «Come non farti fregare»', lavori: [], livello: '', indirizzo: '',
        note: testo + '\n\nRispondere su WhatsApp. Pubblicazione sul blog: solo dopo aver chiesto il consenso, e senza nome.', sopralluogo_richiesto: '', preferenze_impresa: [], consulenza: '', piano: '',
        pagina: 'Blog · domanda', documenti: [], importo: null, pagamento: '', non_sa_cosa_fare: false },
      quotazione: null, impresa_scelta: null, appuntamento: null, utm: ORIG, referrer: ORIG.referrer || document.referrer || '', pagina_ingresso: ORIG.ingresso || location.pathname,
      consensi: { privacy: true, condivisione_imprese: false, marketing: false }, sito_web: f.sito_web.value, meta_ads: null
    };
    var scritta = btn.textContent; btn.disabled = true; btn.textContent = 'Invio…';
    var finito = function (riuscito) {
      btn.disabled = false; btn.textContent = scritta;
      if (riuscito) {
        track('generate_lead', { tipo: 'domanda_blog' });
        form.hidden = true; ok.hidden = false; ok.focus(); ok.scrollIntoView({ block: 'center' });
      } else {
        var link = 'https://wa.me/' + WA + '?text=' + encodeURIComponent('Domanda per il blog EdilMen: ' + testo.slice(0, 900) + ' [G-blog]');
        errore('Invio non riuscito. Riprova tra poco, oppure <a href="' + esc(link) + '" target="_blank" rel="noopener" data-wa="riserva">mandala su WhatsApp</a>: il testo è già pronto.', true);
      }
    };
    fetch('/api/lead', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dati) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { finito(r.ok && j.ok !== false); }); })
      .catch(function () { finito(false); });
  });
}

/* in fondo a ogni risposta: si scrive la domanda e il tasto apre WhatsApp con il testo già pronto e il codice della guida */
$$('form[data-scrivi]').forEach(function (f) {
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = (f.elements.text.value || '').trim().slice(0, 900);
    var url = 'https://wa.me/' + WA + '?text=' + encodeURIComponent((t || f.getAttribute('data-scrivi')) + ' [' + GUIDA + ']');
    track('contatto_whatsapp', { pagina: GUIDA, dove: 'fondo', con_testo: t ? 'si' : 'no' });
    var w = window.open(url, '_blank');
    if (w) { try { w.opener = null; } catch (x) {} } else location.href = url;
  });
});

/* anteprima di una bozza dell'area admin */
var hub = document.body.classList.contains('bl-hub'), qs = new URLSearchParams(location.search), slug = qs.get('a');
if (hub && slug) {
  var s = document.createElement('script'); s.src = '/blog.js';
  s.onload = function () {
    var B = window.EM_BLOG, p = B && B.get(slug);
    if (!p || !(p.status === 'pubblicato' || qs.get('anteprima'))) return;
    if (p.seed && p.status === 'pubblicato' && !qs.get('anteprima')) { location.replace('/blog/' + encodeURIComponent(p.slug) + '/'); return; }
    var main = $('main');
    document.title = p.title + ' | EdilMen';
    main.className = 'bl-wrap'; main.style.maxWidth = '760px';
    main.innerHTML = '<p class="bl-bozza">Anteprima dall\'area admin: questa pagina si vede solo in questo browser.</p>' +
      '<nav class="bl-crumb" aria-label="Percorso"><a href="/">Home</a><span aria-hidden="true">›</span><a href="/blog">Come non farti fregare</a></nav>' +
      '<article class="bl-art"><header class="bl-head"><p class="bl-meta"><span class="bl-cat">' + esc((B.CATS || {})[p.cat] || '') + '</span><span>' + esc(p.read || '') + ' min di lettura</span></p><h1>' + esc(p.title) + '</h1></header>' +
      '<section class="bl-a"><p class="bl-chi"><b>Risponde EdilMen</b></p><p class="bl-lead">' + esc(p.excerpt) + '</p></section>' +
      '<div class="body">' + (p.body || '') + '</div>' +
      ((p.sources || []).length ? '<section class="bl-src"><h2>Fonti</h2><ul>' + p.sources.map(function (x) { return '<li><a href="' + esc(x[1]) + '" target="_blank" rel="noopener">' + esc(x[0]) + '</a></li>'; }).join('') + '</ul></section>' : '') +
      '</article>';
    window.scrollTo(0, 0);
  };
  document.head.appendChild(s);
}
})();
