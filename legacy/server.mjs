// Server della copia identica di edilmen.it: serve i file copiati così come sono.
// Le chiamate /api/* (funzioni del sito attuale) vengono girate al sito originale finché non le riscriviamo qui.
import express from 'express';
import compression from 'compression';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { gestisciLead } from './lead.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const SITE = path.join(here, 'site');
const ORIGIN = process.env.LEGACY_ORIGIN || 'https://www.edilmen.it';
const app = express();
app.disable('x-powered-by');
app.set('trust proxy', 1); // Railway: l'IP vero del visitatore arriva in X-Forwarded-For
app.use(compression());

// Sicurezza (19/12/2026): intestazioni standard su tutte le risposte.
// Niente script-src restrittivo: la pagina usa script in linea; si blocca però l'inserimento in altri siti, i plugin e i form verso domini estranei.
app.use((req, res, next) => {
  res.setHeader('Strict-Transport-Security', 'max-age=31536000; includeSubDomains');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Frame-Options', 'SAMEORIGIN');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  res.setHeader('Permissions-Policy', 'camera=(), geolocation=(self), microphone=(self), payment=(), usb=(), interest-cohort=()');
  res.setHeader('Cross-Origin-Opener-Policy', 'same-origin-allow-popups');
  res.setHeader('Content-Security-Policy', "frame-ancestors 'self'; object-src 'none'; base-uri 'self'; upgrade-insecure-requests");
  next();
});

// Limite di richieste per IP verso /api (moduli, contatti): evita spam e abusi. In memoria: basta un solo processo.
const hits = new Map();
const WINDOW = 10 * 60 * 1000;
function limited(ip, max) {
  const now = Date.now(), h = hits.get(ip) || [];
  const recent = h.filter((t) => now - t < WINDOW);
  recent.push(now); hits.set(ip, recent);
  if (hits.size > 20000) for (const [k, v] of hits) if (!v.length || now - v[v.length - 1] > WINDOW) hits.delete(k);
  return recent.length > max;
}

// Redirect registrati durante la copia
const redirects = new Map();
try {
  const m = JSON.parse(fs.readFileSync(path.join(here, 'manifest.json'), 'utf8'));
  for (const f of m.files) if (f.location) redirects.set(f.path, f.location.replace(/^https?:\/\/(www\.)?edilmen\.it/, ''));
} catch {}

app.get('/healthz', (req, res) => res.json({ ok: true }));

function apiGuard(req, res, next) {
  // il proxy non deve mai chiamare se stesso: se ORIGIN punta a questo stesso server, la richiesta girerebbe in tondo
  if (req.headers['x-edilmen-proxy']) return res.status(508).json({ error: 'Configurazione: LEGACY_ORIGIN punta a questo stesso server' });
  const write = !['GET', 'HEAD', 'OPTIONS'].includes(req.method);
  if (limited((write ? 'w:' : 'r:') + req.ip, write ? 30 : 300)) { res.setHeader('Retry-After', '600'); return res.status(429).json({ error: 'Troppe richieste: riprova tra qualche minuto' }); }
  next();
}

// richieste dei clienti: le gestiamo qui (salvataggio + avvisi email e Telegram), vedi lead.mjs
const LEGACY = /^https?:\/\//.test(process.env.LEGACY_ORIGIN || '') ? process.env.LEGACY_ORIGIN.replace(/\/$/, '') : '';
app.post('/api/lead', apiGuard, express.raw({ type: '*/*', limit: '300kb' }), (req, res) => gestisciLead(req, res, LEGACY).catch((e) => { console.error('[lead]', e && e.message); res.status(500).json({ ok: false }); }));

app.use('/api', apiGuard, express.raw({ type: '*/*', limit: '15mb' }), async (req, res) => {
  try {
    const headers = { ...req.headers };
    for (const h of ['host', 'content-length', 'accept-encoding', 'connection', 'cookie', 'x-forwarded-host']) delete headers[h];
    headers['x-edilmen-proxy'] = '1';
    const r = await fetch(ORIGIN + req.originalUrl, { method: req.method, headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : req.body, redirect: 'manual', signal: AbortSignal.timeout(25000) });
    res.status(r.status);
    r.headers.forEach((v, k) => { if (!['content-encoding', 'content-length', 'transfer-encoding', 'connection', 'set-cookie', 'strict-transport-security', 'content-security-policy', 'x-frame-options'].includes(k)) res.setHeader(k, v); });
    res.send(Buffer.from(await r.arrayBuffer()));
  } catch (e) {
    res.status(502).json({ error: 'Servizio non raggiungibile' });
  }
});

// Sito nuovo (15/12/2026): la pagina iniziale contiene quotatore, Chi siamo, Per le imprese e informativa privacy.
// Le vecchie pagine con lo stesso contenuto portano lì (302: si toglie questa mappa e tornano com'erano).
const NUOVO = new Map([['/rivendica', '/#aziende'], ['/preventivo', '/'], ['/quotatore', '/'], ['/chi-siamo', '/#chi-siamo'], ['/aziende', '/#aziende'], ['/privacy', '/#privacy'], ['/termini', '/#condizioni'], ['/rating', '/#condizioni']]);
app.use((req, res, next) => {
  const to = NUOVO.get(req.path.replace(/(\/|\/index\.html|\.html)$/, '') || '/');
  if (to && (req.method === 'GET' || req.method === 'HEAD')) return res.redirect(302, to);
  next();
});

// 27/12/2026 · niente schede pubbliche delle imprese: EdilMen vive della fee sui lavori, l'impresa si conosce all'appuntamento.
// Le vecchie schede /imprese/<nome> portano alla pagina /imprese (301: le schede non tornano).
app.use((req, res, next) => {
  if ((req.method === 'GET' || req.method === 'HEAD') && /^\/imprese\/[^/]+\/?$/.test(req.path) && !/^\/imprese\/sitemap\.xml$/.test(req.path)) return res.redirect(301, '/imprese');
  next();
});

app.use((req, res, next) => {
  const to = redirects.get(req.path);
  if (to && to !== req.path) return res.redirect(301, to + (req.url.includes('?') ? req.url.slice(req.url.indexOf('?')) : ''));
  next();
});

// cache: pagine sempre fresche; immagini, font, video e librerie per 7 giorni
app.use(express.static(SITE, { extensions: ['html'], index: 'index.html', redirect: false, dotfiles: 'deny',
  setHeaders: (res, file) => { res.setHeader('Cache-Control', /\.(html)$/.test(file) ? 'no-cache' : /[\/](img|fonts|video|vendor)[\/]/.test(file) ? 'public, max-age=604800' : 'public, max-age=3600'); } }));

// /percorso -> /percorso/index.html
app.use((req, res, next) => {
  let p;
  try { p = path.join(SITE, decodeURIComponent(req.path), 'index.html'); } catch { return next(); }
  if (p.startsWith(SITE + path.sep) && fs.existsSync(p)) return res.sendFile(p);
  next();
});

app.use((req, res) => {
  const nf = [path.join(SITE, '404.html'), path.join(SITE, '404', 'index.html')].find((f) => fs.existsSync(f));
  res.status(404);
  if (nf) return res.sendFile(nf);
  res.send('Pagina non trovata');
});

// errori: niente dettagli tecnici al visitatore
app.use((err, req, res, next) => {
  console.error(err && err.stack || err);
  if (res.headersSent) return next(err);
  res.status(err && err.status && err.status < 500 ? err.status : 500).send('Si è verificato un errore. Riprova tra poco.');
});

const port = process.env.PORT || 3000;
app.listen(port, () => console.log('Copia edilmen.it in ascolto su', port));
