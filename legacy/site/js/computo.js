/* Computo dei lavori e cronoprogramma indicativo, mostrati sotto le offerte.
   Le voci e le quantità vengono dalla composizione dei pacchetti del listino EdilMen v1.1 (js/computo-dati.js),
   moltiplicata per le quantità calcolate da js/calcolo.js. Nessun prezzo unitario: solo voci, unità e quantità stimate. */
(function (root) {
'use strict';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const LIV = ['Standard', 'Medio', 'Premium'];
const num = (q, u) => {
  if (u === 'cad') return String(Math.max(1, Math.round(q)));
  const r = q < 10 ? Math.round(q * 10) / 10 : Math.round(q);
  return r.toLocaleString('it-IT');
};
const eur = v => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' €';

/* Componenti che il cliente può togliere (calcolo.js) → capitoli o voci del computo */
const TOLTO = {
  completa: (V, cap) => V === 'V040' ? 'porte' : V === 'V022' || V === 'V015' ? 'rivestimenti' : V === 'V012' || V === 'V011' ? 'cartongesso' : ({
    'Cantiere e sicurezza': 'preparazione', 'Demolizioni e rimozioni': 'demolizioni', 'Murature e tramezzi': 'murature', 'Impianto elettrico': 'elettrico',
    'Impianto idrico-sanitario': 'idraulico', 'Intonaci e massetti': 'massetti', 'Pavimenti e rivestimenti': 'pavimenti', 'Opere da pittore': 'tinteggiatura' }[cap]),
  nuova: (V, cap) => V === 'V040' ? 'porte' : V === 'V080' || V === 'V081' ? 'isolamento' : V === 'V022' ? 'pavimenti' : ({
    'Scavi e fondazioni': 'scavo', 'Opere strutturali': 'struttura', 'Murature e tramezzi': 'muri', 'Impianto elettrico': 'elettrico',
    'Impianto idrico-sanitario': 'idraulico', 'Impianto termico e clima': 'riscaldamento', 'Serramenti': 'serramenti',
    'Pavimenti e rivestimenti': 'pavimenti', 'Opere da pittore': 'tinteggiatura', 'Sistemazioni esterne': 'esterni' }[cap]),
};

function righe(S, C) {
  const D = root.EM_COMPUTO, vv = C.voci(S), L = Math.min(2, S.intervento === 'nuova' && S.nuovaTipo === 'luxury' ? 2 : S.livello ?? 1);
  const pref = { completa: 'cpl_', nuova: 'nuo_' }[S.intervento], tolto = TOLTO[S.intervento];
  const mappa = new Map(), altre = [];
  for (const v of vv) {
    const comp = v.pk && D.comp[v.pk];
    if (!comp) { altre.push({ t: v.n, d: '', u: v.udm, q: v.qta, cap: 'Altre voci' }); continue; }
    for (const [V, inc] of comp) {
      const x = D.voci[V];
      if (pref && tolto) { const k = tolto(V, x.cap); if (k && S.comp && S.comp[pref + k] === false) continue; }
      const q = inc * v.qta;
      if (mappa.has(V)) mappa.get(V).q += q;
      else mappa.set(V, { V, t: x.t, d: x.d, u: x.u, q, cap: x.cap, m: x.m ? x.m[L] : '', peso: x.p[L] || 0 });
    }
  }
  return { lista: [...mappa.values(), ...altre], L };
}

function computo(S, C) {
  const D = root.EM_COMPUTO, { lista, L } = righe(S, C);
  if (!lista.length) return '';
  const ordine = [...D.fasi.flatMap(f => f[1]), 'Voci variabili a misura', 'Altre voci'];
  const caps = ordine.filter(c => lista.some(r => r.cap === c));
  let n = 0;
  const blocchi = caps.map((c, i) => {
    const rr = lista.filter(r => r.cap === c);
    return `<tbody><tr class="cm-cap"><th colspan="4"><span>${String(i + 1).padStart(2, '0')}</span> ${esc(c)}</th></tr>${rr.map(r => `<tr><td class="cm-n">${++n}</td><td><b>${esc(r.t)}</b>${r.d ? `<small>${esc(r.d)}</small>` : ''}${r.m ? `<small class="cm-m">Livello ${LIV[L]}: ${esc(r.m)}, o equivalente di pari fascia</small>` : ''}</td><td class="cm-u">${esc(r.u)}</td><td class="cm-q">${num(r.q, r.u)}</td></tr>`).join('')}</tbody>`;
  }).join('');
  return `<details class="pv-incl cm"><summary>📋 Computo dei lavori · ${n} voci in ${caps.length} categorie</summary>
    <p class="cm-intro">Le lavorazioni comprese nel prezzo, voce per voce. Le quantità sono stimate dalle tue risposte: al sopralluogo l'impresa le misura e l'offerta si conferma sulle quantità reali.</p>
    <div class="cm-wrap"><table class="cm-tab"><thead><tr><th>#</th><th>Lavorazione</th><th>U.M.</th><th>Q.tà ≈</th></tr></thead>${blocchi}</table></div>
    <ul class="cm-cond"><li>Sono comprese solo le lavorazioni elencate. Quelle non scritte non sono comprese.</li><li>Lavori a misura: si paga quanto eseguito davvero, ai prezzi dell'offerta.</li><li>Ogni lavoro in più si concorda per iscritto, con il prezzo, prima di eseguirlo.</li><li>Prezzi IVA esclusa. Pratiche, progettazione e direzione lavori solo se le hai chieste.</li></ul></details>`;
}

function durata(S, C) {
  const D = root.EM_COMPUTO, vv = C.voci(S);
  let lo = 0, hi = 0, primo = true;
  for (const v of vv) {
    const d = v.pk && D.durate[v.pk]; if (!d) continue;
    const [mn, mx, ex, ref] = d;
    const f = ex ? Math.min(2.5, Math.max(0.6, Math.pow((v.qta || ref) / ref, ex))) : 1 + 0.5 * Math.max(0, (v.qta || 1) - 1);
    const k = primo ? 1 : 0.25; primo = false;
    lo += mn * f * k; hi += mx * f * k;
  }
  if (!hi) return null;
  return { lo: Math.max(1, Math.round(lo)), hi: Math.max(1, Math.round(hi)) };
}

function crono(S, C, prezzo) {
  const D = root.EM_COMPUTO, dur = durata(S, C);
  if (!dur) return '';
  const { lista } = righe(S, C);
  const T = (dur.lo + dur.hi) / 2, mesi = T > 20, passo = mesi ? 4.33 : 1, col = Math.max(2, Math.ceil(T / passo));
  // peso di ogni fase = valore delle sue voci (come l'avanzamento economico)
  const fasi = D.fasi.map(([nome, caps]) => ({ nome, w: lista.filter(r => caps.includes(r.cap)).reduce((s, r) => s + r.q * r.peso, 0) })).filter(f => f.w > 0);
  const tot = fasi.reduce((s, f) => s + f.w, 0) || 1;
  let t = 0;
  const n = fasi.length, attesa = fasi.some(f => f.nome.startsWith('Intonaci')) ? Math.max(0.5, T * 0.1) : 0;
  fasi.forEach(f => {
    f.d = Math.max(0.6, (0.55 * f.w / tot + 0.45 / n) * (T - attesa));
    f.a = f.nome === 'Impianti' ? Math.max(0, t - f.d * 0.3) : t; t = f.a + f.d;
    if (attesa && f.nome.startsWith('Intonaci')) { f.pausa = attesa; t += attesa; }
  });
  const scala = T / t; fasi.forEach(f => { f.a *= scala; f.d *= scala; if (f.pausa) f.pausa *= scala; f.b = f.a + f.d; });
  const head = Array.from({ length: col }, (_, i) => `<th>${mesi ? 'M' : 'S'}${i + 1}</th>`).join('');
  const pc = x => (x / (col * passo) * 100).toFixed(1);
  const bar = f => `<td colspan="${col}" class="cr-bar"><i style="left:${pc(f.a)}%;width:${pc(f.d)}%"></i>${f.pausa ? `<i class="cr-pausa" title="Asciugatura" style="left:${pc(f.b)}%;width:${pc(f.pausa)}%"></i>` : ''}</td>`;
  const quando = w => mesi ? `mese ${Math.max(1, Math.ceil(w / 4.33))}` : `settimana ${Math.max(1, Math.ceil(w))}`;
  const sal = ((root.EM_LISTINO || {}).parametri || {}).sal || (root.EM_LISTINO || {}).sal || [['Firma del contratto', 0.1], ['Avvio cantiere', 0.3], ['Metà opere', 0.3], ['Fine opere', 0.2], ['Collaudo e consegna documenti', 0.1]];
  const momento = [ 'alla firma', quando(0.1), quando(T / 2), quando(T), 'alla consegna' ];
  const esterni = lista.some(r => ['Involucro e coperture', 'Scavi e fondazioni', 'Opere strutturali', 'Sistemazioni esterne'].includes(r.cap));
  const massetti = lista.some(r => r.cap === 'Intonaci e massetti');
  const serve = ['Accesso libero al cantiere e uno spazio per materiali e cassone delle macerie',
    'Acqua e corrente utilizzabili dal cantiere',
    S.intervento === 'nuova' ? 'Permesso di costruire rilasciato prima dell\'inizio' : 'Locali liberi da mobili e oggetti, salvo accordi diversi',
    'Scelta dei materiali (pavimenti, sanitari, porte) entro le date indicate dall\'impresa',
    'Un referente raggiungibile per le decisioni in corso d\'opera'];
  if (S.immobile === 'app' || S.immobile === 'condo') serve.push('Avviso all\'amministratore di condominio per orari e parti comuni');
  const sapere = ['Le settimane sono lavorative e partono dalla data di inizio scritta nel contratto',
    'Alcune forniture (serramenti, sanitari, porte) vanno ordinate per tempo: le date di consegna le conferma l\'impresa',
    'Ogni variazione si concorda per iscritto prima di eseguirla e può spostare i tempi'];
  if (massetti) sapere.push('Massetti e intonaci devono asciugare prima delle finiture: è un\'attesa tecnica, non un fermo del cantiere');
  if (esterni) sapere.push('Getti e lavori esterni solo con meteo adatto e temperature sopra 5 °C');
  if (S.intervento === 'nuova') sapere.push('Dopo i getti si rispettano i tempi di maturazione del calcestruzzo prima di caricare le strutture');
  return `<details class="pv-incl cr"><summary>🗓️ Cronoprogramma indicativo · circa ${dur.lo === dur.hi ? dur.lo : dur.lo + '–' + dur.hi} ${mesi ? 'settimane (' + Math.round(dur.lo / 4.33) + '–' + Math.round(dur.hi / 4.33) + ' mesi)' : 'settimane'} di lavoro</summary>
    <p class="cm-intro">Le fasi in ordine di cantiere. Le date precise le fissa l'impresa nel contratto, dopo il sopralluogo.</p>
    <div class="cm-wrap"><table class="cr-tab"><thead><tr><th>Fase</th>${head}</tr></thead><tbody>${fasi.map((f, i) => `<tr><th><span>${i + 1}</span> ${esc(f.nome)}</th>${bar(f)}</tr>`).join('')}</tbody></table></div>
    ${fasi.some(f => f.pausa) ? '<p class="cm-intro"><i class="cr-leg"></i> Tratteggio: asciugatura di massetti e intonaci prima delle finiture.</p>' : ''}<h3>Traguardi</h3><ol class="cr-trag">${fasi.map(f => `<li><b>${esc(f.nome)}</b> completata entro ${quando(f.b)}</li>`).join('')}</ol>
    <h3>Pagamenti a stato avanzamento lavori</h3><table class="cr-sal"><tbody>${sal.map(([n, p], i) => `<tr><td>${esc(n)}</td><td>${momento[i] || ''}</td><td>${Math.round(p * 100)}%</td><td>${prezzo ? '≈ ' + eur(prezzo * p) : ''}</td></tr>`).join('')}</tbody></table>
    <p class="cm-intro">Importi sull'offerta scelta, IVA esclusa. Le quote definitive sono quelle del contratto.</p>
    <div class="cr-due"><div><h3>Cosa serve da te</h3><ul>${serve.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>Da sapere</h3><ul>${sapere.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div></div></details>`;
}

root.EM_COMPUTO_UI = { computo, crono, righe, durata };
if (typeof module !== 'undefined' && module.exports) module.exports = root.EM_COMPUTO_UI;
})(typeof window !== 'undefined' ? window : globalThis);
