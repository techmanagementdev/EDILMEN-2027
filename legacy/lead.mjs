// Richieste dal sito (sopralluogo, computo, convenzione, accesso, informazioni): un solo punto di arrivo.
// Per ogni richiesta, in parallelo:
//   1. salvataggio nel vecchio sistema (Supabase, tramite LEGACY_ORIGIN/api/lead): si vede in edilmen.it/app.
//      Solo per le richieste di sopralluogo: le altre il vecchio sistema le rifiuta (vedi salvaVecchio)
//   2. salvataggio nel Postgres di Railway, se c'è DATABASE_URL (tabella edilmen_richieste)
//   3. email di avviso: con RESEND_API_KEY (consigliato su Railway) oppure GMAIL_USER + GMAIL_APP_PASSWORD
//   4. messaggio Telegram: TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_IDS (uno o più id separati da virgola)
// Variabili: NOTIFY_EMAILS (destinatari, separati da virgola; predefinito edilmen.info@gmail.com), MAIL_FROM.
// La richiesta è accettata se l'ha ricevuta almeno un canale che qualcuno guarda (vecchio sistema, email, Telegram);
// altrimenti il sito mostra «Invio non riuscito» e l'email pronta. Il database da solo non basta: è la copia di sicurezza,
// da cui una richiesta si recupera sempre (30/12/2026: tre richieste rifiutate dal vecchio sistema erano andate perse).

const TIPI = {
  sopralluogo: 'Sopralluogo da fissare',
  computo: 'Richiesta computo',
  impresa: 'Impresa che vuole convenzionarsi',
  convenzione: 'Impresa che vuole convenzionarsi',
  accesso: 'Richiesta di accesso area clienti',
  documenti: 'Invio documenti',
  informazioni: 'Richiesta di informazioni',
};

const clean = (v, n = 300) => String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').trim().slice(0, n);
const list = (v) => (Array.isArray(v) ? v.map((x) => clean(typeof x === 'object' ? x.nome || x.name || JSON.stringify(x) : x, 120)).filter(Boolean) : []);
const eur = (n) => (Number(n) > 0 ? Math.round(Number(n)).toLocaleString('it-IT') + ' €' : '');

export function riassunto(b) {
  const L = b.lavoro || {}, q = b.quotazione || {};
  const kind = clean(L.richiesta || b.tipo, 40) || 'informazioni';
  const nome = [clean(b.nome, 80), clean(b.cognome, 80)].filter(Boolean).join(' ') || 'Senza nome';
  const tel = clean(b.telefono, 40), mail = clean(b.email, 120);
  const REG = { taa: 'Trentino-Alto Adige', ven: 'Veneto', fvg: 'Friuli-Venezia Giulia' };   // codici del vecchio gestionale
  const zona = [clean(b.comune, 80), REG[b.regione] || clean(b.regione, 80), L.zona_prezzi && 'prezzi zona ' + clean(L.zona_prezzi, 40)].filter(Boolean).join(', ');
  const wa = tel.replace(/\D/g, '').replace(/^00/, '');
  const waLink = wa ? 'https://wa.me/' + (/^3\d{8,9}$/.test(wa) ? '39' + wa : wa) : '';
  const righe = [
    ['Richiesta', TIPI[kind] || kind],
    ['Nome', nome],
    ['Telefono', tel],
    ['WhatsApp', waLink],
    ['Email', mail],
    ['Contattare via', clean(b.canale_contatto, 20)],
    ['Zona', zona],
    ['Indirizzo', clean(L.indirizzo, 200)],
    ['Sopralluogo richiesto', clean(L.sopralluogo_richiesto, 120)],
    ['Vuole iniziare', clean(L.inizio || b.inizio, 40)],
    ['Lavori', clean(L.descrizione, 400) || list(L.lavori).join(', ')],
    ['Livello', clean(L.livello, 40)],
    ['Prezzo stimato', eur(q.offerta || q.media || L.importo)],
    ['Consulenza', clean(L.consulenza, 120)],
    ['Piano', clean(L.piano, 40)],
    ['Documenti', list(L.documenti).join(', ')],
    ['Note', clean(L.note, 1500)],
    ['Consenso condivisione con imprese', b.consensi && b.consensi.condivisione_imprese ? 'sì' : 'no'],
    ['Pagina', clean(L.pagina || b.pagina_ingresso, 120)],
    ['Origine', (() => { const o = b.utm && typeof b.utm === 'object' ? b.utm : (b.origine || {}); return ['da', 'z', 'c', 'utm_source', 'utm_campaign'].map((k) => o[k] && k + '=' + clean(o[k], 60)).filter(Boolean).join(' · ') || clean(o.referrer, 120); })()],
    ['Consenso marketing', b.consensi ? (b.consensi.marketing ? 'sì' : 'no') : ''],
  ].filter(([, v]) => v);
  const titolo = `[EdilMen] Nuova richiesta · ${TIPI[kind] || kind} · ${nome}${zona ? ' · ' + clean(b.comune, 60) : ''}`;
  const testo = righe.map(([k, v]) => `${k}: ${v}`).join('\n') + `\nRicevuta: ${new Date().toLocaleString('it-IT', { timeZone: 'Europe/Rome' })}`;
  return { kind, nome, titolo, testo };
}

async function inviaEmail(r) {
  const to = (process.env.NOTIFY_EMAILS || 'edilmen.info@gmail.com').split(',').map((s) => s.trim()).filter(Boolean);
  if (process.env.RESEND_API_KEY) {
    const res = await fetch('https://api.resend.com/emails', {
      method: 'POST', signal: AbortSignal.timeout(15000),
      headers: { Authorization: 'Bearer ' + process.env.RESEND_API_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: process.env.MAIL_FROM || 'EdilMen <onboarding@resend.dev>', to, subject: r.titolo, text: r.testo }),
    });
    if (!res.ok) {
      // motivo del rifiuto nel registro, con gli indirizzi email coperti (ab***@dominio)
      const m = await res.json().catch(() => ({}));
      const motivo = String([m.name, m.message].filter(Boolean).join(': ')).replace(/([\w.+-]{1,2})[\w.+-]*@/g, '$1***@').slice(0, 300);
      throw new Error('resend ' + res.status + (motivo ? ' ' + motivo : ''));
    }
    return true;
  }
  if (process.env.GMAIL_USER && process.env.GMAIL_APP_PASSWORD) {
    const { default: nodemailer } = await import('nodemailer');
    const t = nodemailer.createTransport({ service: 'gmail', auth: { user: process.env.GMAIL_USER, pass: process.env.GMAIL_APP_PASSWORD }, connectionTimeout: 15000 });
    await t.sendMail({ from: process.env.MAIL_FROM || `EdilMen <${process.env.GMAIL_USER}>`, to, subject: r.titolo, text: r.testo });
    return true;
  }
  return false;
}

async function inviaTelegram(r) {
  const tok = process.env.TELEGRAM_BOT_TOKEN, ids = (process.env.TELEGRAM_CHAT_IDS || '').split(',').map((s) => s.trim()).filter(Boolean);
  if (!tok || !ids.length) return false;
  const text = ('🔔 ' + r.titolo.replace('[EdilMen] ', '') + '\n\n' + r.testo).slice(0, 4000);
  const out = await Promise.allSettled(ids.map((chat_id) => fetch(`https://api.telegram.org/bot${tok}/sendMessage`, {
    method: 'POST', signal: AbortSignal.timeout(15000), headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id, text, disable_web_page_preview: true }),
  }).then((x) => { if (!x.ok) throw new Error('telegram ' + x.status); })));
  return out.some((o) => o.status === 'fulfilled');
}

let pool = null, pronto = null;
async function salvaDb(b, r) {
  if (!process.env.DATABASE_URL) return false;
  if (!pool) {
    const { default: pg } = await import('pg');
    pool = new pg.Pool({ connectionString: process.env.DATABASE_URL, max: 3, ssl: /sslmode=require/.test(process.env.DATABASE_URL) ? { rejectUnauthorized: false } : undefined });
    pronto = pool.query(`create table if not exists edilmen_richieste (id bigserial primary key, ricevuta timestamptz not null default now(), tipo text, nome text, stato text not null default 'nuova', dati jsonb not null)`);
  }
  await pronto;
  await pool.query('insert into edilmen_richieste (tipo, nome, dati) values ($1, $2, $3)', [r.kind, r.nome, b]);
  return true;
}

async function salvaVecchio(raw, req, origin, b) {
  if (!origin) return false;
  // Verificato il 30/12/2026 sul sito vero: il vecchio gestionale accetta solo le richieste con il consenso a condividere
  // i contatti con le imprese (errore 422, campo consenso_condivisione_imprese). Quel consenso c'è nel sopralluogo e non
  // nelle altre richieste (convenzione, accesso, informazioni, domande del blog): quelle non gliele mandiamo, e il consenso non si inventa.
  if (!(b && b.consensi && b.consensi.condivisione_imprese === true)) return false;
  const res = await fetch(origin + '/api/lead', {
    method: 'POST', signal: AbortSignal.timeout(20000),
    headers: { 'Content-Type': 'application/json', 'x-edilmen-proxy': '1', 'x-forwarded-for': req.ip || '', 'user-agent': req.headers['user-agent'] || '' },
    body: raw,
  });
  // il motivo del rifiuto va nel registro, senza indirizzi né numeri: serve per correggere il formato che mandiamo
  const pulito = (t) => String(t || '').replace(/\s+/g, ' ').replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '‹email›').replace(/\d{5,}/g, '‹n›').slice(0, 400);
  if (!res.ok) { let perche = ''; try { perche = pulito(await res.text()); } catch {} throw new Error('legacy ' + res.status + (perche ? ' · ' + perche : '')); }
  let j = {}; try { j = await res.json(); } catch {}
  if (j.ok === false) throw new Error('legacy rifiutata' + (j.error || j.message ? ' · ' + pulito(j.error || j.message) : ''));
  return true;
}

export async function gestisciLead(req, res, origin) {
  let b;
  try { b = JSON.parse(req.body.toString('utf8') || '{}'); } catch { return res.status(400).json({ ok: false, error: 'Dati non validi' }); }
  if (!b || typeof b !== 'object' || Array.isArray(b)) return res.status(400).json({ ok: false, error: 'Dati non validi' });
  // campo trappola per i robot: le persone non lo vedono e lo lasciano vuoto
  if (clean(b.sito_web)) return res.json({ ok: true });
  const contatto = clean(b.telefono) || clean(b.email);
  if (!contatto) return res.status(400).json({ ok: false, error: 'Manca un contatto' });
  const r = riassunto(b), raw = JSON.stringify(b);
  const esiti = await Promise.allSettled([salvaVecchio(raw, req, origin, b), salvaDb(b, r), inviaEmail(r), inviaTelegram(r)]);
  const nomi = ['vecchio sistema', 'database', 'email', 'telegram'];
  esiti.forEach((e, i) => { if (e.status === 'rejected') console.error('[lead]', nomi[i], e.reason && e.reason.message); });
  const riuscito = (i) => esiti[i].status === 'fulfilled' && esiti[i].value === true;
  const ok = riuscito(0) || riuscito(2) || riuscito(3);   // il database (1) è solo la copia di sicurezza
  console.log('[lead]', r.kind, ok ? 'ricevuta' : (riuscito(1) ? 'NON ricevuta (salvata nel database)' : 'NON ricevuta'), esiti.map((e, i) => nomi[i] + ':' + (e.status === 'fulfilled' ? (e.value ? 'ok' : 'off') : 'errore')).join(' '));
  return res.status(ok ? 200 : 502).json({ ok });
}
