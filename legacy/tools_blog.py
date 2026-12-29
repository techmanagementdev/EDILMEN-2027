#!/usr/bin/env python3
"""Blog «Come non farti fregare»: domande e risposte (29/12/2026, richiesta di Ermete).

Che cosa fa
- legge i testi delle guide in blog/guide-*.txt (formato semplice, vedi sotto), i disegni in blog/figure_guide.py,
  le otto guide nate con il modello precedente in blog/guide-prima.json e le domande dei lettori in blog/domande.json;
- scrive una pagina vera per ogni guida, site/blog/<indirizzo>/index.html: domanda in testa (nome riservato, asterischi),
  risposta di EdilMen, indice, disegni, riquadro «Nel Nord-Est», domande frequenti, fonti, dati strutturati per Google;
- rifà site/blog/index.html: perché esiste questo spazio, elenco delle domande con filtri e ricerca, modulo «Fai la tua domanda»
  (arriva come richiesta di informazioni su /api/lead, quindi in area admin e negli avvisi);
- aggiorna il blocco «Domande e risposte» nella sezione «Come non farti fregare» della home e l'elenco in llms.txt.
Tutte le guide si leggono per intero, senza registrazione. WhatsApp in chat diretta, numero mai scritto.

Formato dei testi (una guida comincia con «=== indirizzo»)
  titolo, seo (titolo per Google, max 60), meta (max 158), kw, cat, cover, alt, lead, domanda, vedi (guide collegate), calc, pk
  breve: tre righe «- …»; poi «---» e il testo: «## titolo», «### sottotitolo», elenchi «- » e «1. », tabelle «| a | b |»,
  riquadri «!trucco», «!rischio», «!nota», «!zona» (Nel Nord-Est), «!mito falso || vero», «!num cifra || testo»,
  «@fig nome || didascalia», «@calc» (tasto del calcolatore), **termine chiave**, ==frase da ricordare==, [testo](#indirizzo-guida o URL)
  poi «faq:» con righe «? domanda» / «! risposta» e «fonti:» con righe «- Nome | URL».

Uso: python3 tools_blog.py site      (si rilancia senza danni; poi python3 tools_sitemap.py site)
"""
import glob, html, json, os, re, sys, urllib.parse

sys.dont_write_bytecode = True          # niente file .pyc nel repository
QUI = os.path.dirname(os.path.abspath(__file__))
SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
sys.path.insert(0, os.path.join(QUI, 'blog'))
from figure_guide import FIG
from tools_pagine import testata, PIEDE

BASE = 'https://www.edilmen.it'
WA = '393929979051'
AGGIORNATE = '2026-12-29'          # data delle 24 guide nuove
CSSV, JSV = 5, 5                   # versione di foglio di stile e script: si alza a ogni modifica, così la cache non serve i vecchi
SEZIONE = 'Come non farti fregare'
CATS = [('energia', 'Energia e impianti'), ('regole', 'Bonus e permessi'), ('costi', 'Costi e preventivi'),
        ('costruire', 'Costruire casa'), ('vivere', 'Casa e vita'), ('immobili', 'Immobili ed eredità')]
CATN = dict(CATS)
PACCHETTI = ('', 'completa', 'leggera', 'bagno', 'pavimenti', 'pitture', 'cartongesso', 'fotovoltaico', 'bolletta', 'casa')
MESI = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
ZONE = ['Trentino-Alto Adige', 'Veneto', 'Friuli Venezia Giulia']
AVVISI, LINKS = [], []
e = lambda s: html.escape(str(s), quote=True)

def data_it(d):
    a, m, g = d.split('-')
    return f'{int(g)} {MESI[int(m) - 1]} {a}'

def wa(testo):
    return 'https://wa.me/' + WA + '?text=' + urllib.parse.quote(testo)

def codice(slug):
    return 'G-' + slug[:40]

def cta(a):
    """Tasto verso il calcolatore, con l'origine della richiesta: ?lavoro=<pacchetto>&da=G-<guida>."""
    pk = a.get('pk', '')
    return f'/?lavoro={pk}&da={codice(a["slug"])}' if pk else f'/?da={codice(a["slug"])}#preventivo'

def ancora(t, usate):
    s = re.sub(r'<[^>]+>', '', t).lower()
    for a, b in (('àáâ', 'a'), ('èéê', 'e'), ('ìí', 'i'), ('òó', 'o'), ('ùú', 'u')):
        for c in a: s = s.replace(c, b)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:48].strip('-') or 'parte'
    k, n = s, 2
    while k in usate: k = f'{s}-{n}'; n += 1
    usate.add(k)
    return k

# ---------------------------------------------------------------- dal testo semplice all'HTML
def inline(t, slug=''):
    t = html.escape(t, quote=False)
    def link(m):
        txt, url = m.group(1), m.group(2)
        if url.startswith('#'):
            LINKS.append((slug, url[1:]))
            return f'<a href="/blog/{url[1:]}/">{txt}</a>'
        if url.startswith(BASE): url = url[len(BASE):] or '/'
        if url.startswith('/'):
            if url.startswith('/blog/'): LINKS.append((slug, url.strip('/').split('/')[-1]))
            return f'<a href="{url}">{txt}</a>'
        return f'<a href="{url}" target="_blank" rel="noopener">{txt}</a>'
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b class="k">\1</b>', t)
    t = re.sub(r'==(.+?)==', r'<mark>\1</mark>', t)
    t = re.sub(r'(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])', r'<i>\1</i>', t)
    return t

ETICHETTE = {'trucco': 'Trucco del mestiere', 'rischio': 'Rischio', 'nota': 'Nota', 'zona': 'Nel Nord-Est'}

def blocchi(righe, a):
    """Testo -> HTML. Restituisce anche l'indice: [(ancora, titolo)] dei titoli di secondo livello."""
    out, i, slug, indice, usate = [], 0, a['slug'], [], set()
    speciale = lambda s: s.startswith(('## ', '### ', '|', '- ', '!', '@')) or re.match(r'^\d+\. ', s)
    while i < len(righe):
        ln = righe[i].strip()
        if not ln:
            i += 1; continue
        if ln.startswith('## '):
            t = inline(ln[3:], slug); k = ancora(t, usate); indice.append((k, re.sub(r'<[^>]+>', '', t)))
            out.append(f'<h2 id="{k}">{t}</h2>'); i += 1
        elif ln.startswith('### '):
            out.append(f'<h3>{inline(ln[4:], slug)}</h3>'); i += 1
        elif ln.startswith('|'):
            rows = []
            while i < len(righe) and righe[i].strip().startswith('|'):
                rows.append([c.strip() for c in righe[i].strip().strip('|').split('|')]); i += 1
            n = len(rows[0])
            for r in rows:
                if len(r) != n: AVVISI.append(f'{slug}: riga di tabella con {len(r)} celle invece di {n}: {r[0]}')
            th = ''.join(f'<th scope="col">{inline(c, slug)}</th>' for c in rows[0])
            tb = ''.join('<tr>' + ''.join(f'<td>{inline(c, slug)}</td>' for c in r) + '</tr>' for r in rows[1:])
            out.append(f'<div class="tw" tabindex="0"><table class="c{n}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
        elif ln.startswith('- '):
            it = []
            while i < len(righe) and righe[i].strip().startswith('- '):
                it.append(f'<li>{inline(righe[i].strip()[2:], slug)}</li>'); i += 1
            out.append('<ul>' + ''.join(it) + '</ul>')
        elif re.match(r'^\d+\. ', ln):
            it = []
            while i < len(righe) and re.match(r'^\d+\. ', righe[i].strip()):
                it.append(f'<li>{inline(re.sub(r"^[0-9]+[.] ", "", righe[i].strip()), slug)}</li>'); i += 1
            out.append('<ol>' + ''.join(it) + '</ol>')
        elif ln.startswith('!'):
            m = re.match(r'^!(trucco|rischio|mito|num|nota|zona) (.*)$', ln)
            if not m: sys.exit(f'{slug}: riquadro non riconosciuto: {ln[:50]}')
            k, body = m.group(1), m.group(2)
            if k == 'mito':
                a1, a2 = [x.strip() for x in body.split('||')]
                out.append(f'<aside class="co mito"><p><span class="col">Mito</span> {inline(a1, slug)}</p><p><span class="col v">Vero</span> {inline(a2, slug)}</p></aside>')
            elif k == 'num':
                a1, a2 = [x.strip() for x in body.split('||')]
                out.append(f'<aside class="co num"><strong>{inline(a1, slug)}</strong><p>{inline(a2, slug)}</p></aside>')
            else:
                out.append(f'<aside class="co {k}"><span class="col">{ETICHETTE[k]}</span><p>{inline(body, slug)}</p></aside>')
            i += 1
        elif ln.startswith('@fig '):
            nome, dida = [x.strip() for x in ln[5:].split('||')]
            if nome not in FIG: sys.exit(f'{slug}: disegno mancante: {nome}')
            out.append(f'<figure class="fig">{FIG[nome]}<figcaption>{inline(dida, slug)}</figcaption></figure>'); i += 1
        elif ln.startswith('@calc'):
            out.append(f'<p class="bl-calc">{tasto_calc(a, "testo")}</p>'); i += 1
        elif ln.startswith('@gate'):
            i += 1                      # il blocco di registrazione della simulazione non è online
        else:
            buf = []
            while i < len(righe) and righe[i].strip() and not speciale(righe[i].strip()):
                buf.append(righe[i].strip()); i += 1
            out.append(f'<p>{inline(" ".join(buf), slug)}</p>')
    return ''.join(out), indice

def parole(h):
    h = re.sub(r'<svg.*?</svg>', ' ', h, flags=re.S)
    return len(re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', h)))

def leggi(txt):
    arts = []
    for pezzo in re.split(r'^=== ', txt, flags=re.M)[1:]:
        testa, resto = pezzo.split('\n---\n', 1)
        hl = testa.split('\n')
        a = {'slug': hl[0].strip(), 'breve': []}
        chiave = None
        for ln in hl[1:]:
            if ln.startswith('- ') and chiave == 'breve':
                a['breve'].append(ln[2:].strip())
            elif ':' in ln:
                chiave, v = ln.split(':', 1); chiave = chiave.strip()
                if chiave != 'breve': a[chiave] = v.strip()
        corpo, coda = resto.split('\nfaq:\n', 1)
        faqt, fontit = coda.split('\nfonti:\n', 1)
        a['_corpo'] = corpo.split('\n')
        a['_faq'] = [(q.strip(), r.strip()) for q, r in re.findall(r'^\? (.*)\n! (.*)$', faqt, flags=re.M)]
        a['_fonti'] = []
        for ln in fontit.strip().split('\n'):
            if ln.startswith('- '):
                p = [x.strip() for x in ln[2:].split(' | ')]
                a['_fonti'].append([p[0], p[1] if len(p) > 1 else ''])
        arts.append(a)
    return arts

def evidenzia(h, espressioni):
    """Mette in grassetto la prima volta che compare ogni parola cercata (fuori da titoli, link, tabelle e disegni)."""
    fatte, out, chiusi = set(), [], 0
    for tok in re.split(r'(<svg.*?</svg>|<[^>]+>)', h, flags=re.S):
        if tok.startswith('<'):
            m = re.match(r'<(/?)(a|b|strong|mark|h2|h3|th|figcaption|summary|i)\b', tok)
            if m: chiusi += -1 if m.group(1) else 1
            out.append(tok); continue
        if chiusi > 0 or not tok.strip():
            out.append(tok); continue
        for n, rx in enumerate(espressioni):
            if n in fatte: continue
            m = re.search(r'(?<![\w>])(?:' + rx + r')(?![\w<])', tok, flags=re.I)
            if m and '\x00' not in tok[max(0, m.start() - 1):m.end() + 1]:
                tok = tok[:m.start()] + '\x00' + m.group(0) + '\x01' + tok[m.end():]; fatte.add(n)
        out.append(tok)
    return ''.join(out).replace('\x00', '<strong class="kw">').replace('\x01', '</strong>')

_dim = {}
def foto(nome):
    """Percorso e misure della foto di copertina (le foto sono già nel sito)."""
    if nome.startswith('/'): rel = nome.lstrip('/')
    else: rel = next((p for p in (f'img/prezzi/{nome}', f'img/blog/{nome}', f'img/{nome}') if os.path.exists(os.path.join(SITE, p))), None)
    if not rel or not os.path.exists(os.path.join(SITE, rel)): sys.exit('foto mancante: ' + nome)
    if rel not in _dim:
        try:
            from PIL import Image
            _dim[rel] = Image.open(os.path.join(SITE, rel)).size
        except Exception:
            _dim[rel] = (1200, 630) if rel.endswith('.jpg') else (900, 678)
    return '/' + rel, _dim[rel]

def carica():
    evid = json.load(open(os.path.join(QUI, 'blog', 'parole.json'), encoding='utf-8'))
    guide = []
    for f in sorted(glob.glob(os.path.join(QUI, 'blog', 'guide-*.txt'))):
        guide += leggi(open(f, encoding='utf-8').read())
    out = []
    for n, a in enumerate(guide, 1):
        s = a['slug']
        for k in ('titolo', 'seo', 'meta', 'kw', 'cat', 'cover', 'alt', 'lead', 'calc', 'domanda'):
            if not a.get(k): sys.exit(f"{s}: manca '{k}'")
        if a['cat'] not in CATN: sys.exit(f'{s}: categoria sconosciuta {a["cat"]}')
        if a.get('pk', '') not in PACCHETTI: sys.exit(f'{s}: pacchetto sconosciuto {a["pk"]}')
        if len(a['seo']) > 60: AVVISI.append(f'{s}: titolo per Google di {len(a["seo"])} caratteri')
        if len(a['meta']) > 158: AVVISI.append(f'{s}: descrizione di {len(a["meta"])} caratteri')
        if len(a['breve']) != 3: AVVISI.append(f"{s}: «in breve» con {len(a['breve'])} punti")
        if len(a['_faq']) < 3: AVVISI.append(f'{s}: solo {len(a["_faq"])} domande frequenti')
        if not a['_fonti']: AVVISI.append(f'{s}: nessuna fonte')
        corpo, indice = blocchi(a['_corpo'], a)
        if '<figure class="fig">' not in corpo: AVVISI.append(f'{s}: nessun disegno')
        faq = [[q, inline(r, s)] for q, r in a['_faq']]
        tutto = ' '.join([a['titolo'], a['lead'], a['domanda'], corpo, ' '.join(q + r for q, r in faq)])
        piano = re.sub(r'<[^>]+>', ' ', re.sub(r'<svg.*?</svg>', ' ', tutto, flags=re.S))
        for no in (r'\bgar[ae]\b', r'può solo scendere', r'€\s*/\s*m', r'euro al metro', r'\bal mq\b', r'392\s?997', r'consulenza gratuita', r'\blead\b'):
            m = re.search(no, piano, flags=re.I)
            if m: AVVISI.append(f'{s}: contiene «{m.group(0)}»')
        tot = parole(corpo) + sum(len(re.findall(r'\w+', q + ' ' + re.sub(r'<[^>]+>', ' ', r))) for q, r in faq) + len(re.findall(r'\w+', a['lead'] + ' '.join(a['breve'])))
        src, dim = foto(a['cover'])
        out.append(dict(slug=s, nuova=True, sigla=f'BL-{n:02d}', cat=a['cat'], date=AGGIORNATE, mod=AGGIORNATE, read=max(3, round(tot / 190)), parole=tot,
                        title=a['titolo'], seo=a['seo'], meta=a['meta'], keyword=a['kw'], excerpt=a['lead'], domanda=a['domanda'],
                        cover=src, dim=dim, alt=a['alt'], calc=a['calc'], pk=a.get('pk', ''), breve=[inline(b, s) for b in a['breve']],
                        body=evidenzia(corpo, evid.get(s, {}).get('kw', [])), indice=indice, faq=faq, fonti=a['_fonti'],
                        vedi=[x.strip() for x in a.get('vedi', '').split(',') if x.strip()]))
    for v in json.load(open(os.path.join(QUI, 'blog', 'guide-prima.json'), encoding='utf-8')):
        src, dim = foto(v['cover'])
        usate, indice = set(), []
        def h2(m):
            k = ancora(m.group(1), usate); indice.append((k, re.sub(r'<[^>]+>', '', m.group(1)))); return f'<h2 id="{k}">{m.group(1)}</h2>'
        body = re.sub(r'<h2>(.*?)</h2>', h2, v['body'])
        body = re.sub(r'<table>', '<div class="tw" tabindex="0"><table>', body).replace('</table>', '</table></div>')
        out.append(dict(slug=v['slug'], nuova=False, cat=v['cat'], date=v['date'], mod=AGGIORNATE, read=v['read'], parole=parole(body), title=v['title'], seo=v['seo'],
                        meta=v['meta'], keyword=v['keyword'], excerpt=v['excerpt'], domanda=v['domanda'], cover=src, dim=dim, alt='', calc='Calcola il prezzo dei lavori',
                        pk=v.get('pk', ''), breve=[], body=body, indice=indice, faq=[], fonti=v['fonti'], vedi=v['vedi'], nota=v.get('nota', '')))
    slugs = {a['slug'] for a in out}
    for da, a_ in LINKS:
        if a_ not in slugs: AVVISI.append(f'{da}: link a una guida che non esiste: {a_}')
    for a in out:
        for x in a['vedi']:
            if x not in slugs: AVVISI.append(f'{a["slug"]}: guida collegata che non esiste: {x}')
    return out

# ---------------------------------------------------------------- pezzi comuni delle pagine
ICO_WA = ('<svg class="wai" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 1.8a8.2 8.2 0 1 1-4.2 15.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 0 1 12 3.800z'
          'm-3 4c-.2 0-.5 0-.7.300-.3.300-1 1-1 2.400s1 2.800 1.200 3c.1.200 2 3.200 5 4.400 2.500 1 3 .800 3.500.700.600-.100 1.800-.700 2-1.400.300-.700.300-1.300.200-1.400l-.400-.300-1.800-.900c-.300-.100-.500-.100-.700.200l-.800 1c-.100.200-.300.200-.600.100-1.500-.800-2.500-1.400-3.500-3.100-.200-.300 0-.400.100-.600l.500-.600.300-.500v-.500l-.800-2c-.200-.500-.400-.500-.600-.500z"/></svg>')

ICO_ORA = ('<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2.4"/>'
           '<path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>')

def minuti(n):
    return '1 minuto' if n == 1 else f'{n} minuti'

def testa(titolo, descr, canonico, img, tipo, ld, extra=''):
    return ('<!doctype html>\n<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">'
            f'<title>{e(titolo)}</title><meta name="description" content="{e(descr)}"><link rel="canonical" href="{BASE}{canonico}">'
            '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
            f'<meta property="og:type" content="{tipo}"><meta property="og:site_name" content="EdilMen"><meta property="og:locale" content="it_IT"><meta property="og:title" content="{e(titolo)}">'
            f'<meta property="og:description" content="{e(descr)}"><meta property="og:url" content="{BASE}{canonico}"><meta property="og:image" content="{BASE}{img}"><meta name="twitter:card" content="summary_large_image">'
            + extra + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
            f'<link rel="stylesheet" href="/css/edm-pagine.css?v=4"><link rel="stylesheet" href="/css/edm-blog.css?v={CSSV}"></head>')

CODA = f'<script src="/js/edm-blog.js?v={JSV}" defer></script><script src="/js/consenso.js" defer></script></body></html>\n'
EDITORE = {'@type': 'Organization', 'name': 'EdilMen', 'url': BASE + '/', 'logo': {'@type': 'ImageObject', 'url': BASE + '/img/icona-512.png'}}
PUBBLICO = {'@type': 'Audience', 'audienceType': 'Chi ristruttura o costruisce casa', 'geographicArea': [{'@type': 'AdministrativeArea', 'name': z} for z in ZONE]}

def tasto_wa(a, testo, dove=''):
    """Tasto verde che apre la chat WhatsApp con il messaggio già scritto e il codice della guida. «dove» dice in che punto della pagina si trova."""
    msg = f'Ciao EdilMen, ho letto la risposta «{a["title"].split(":")[0]}» e ho una domanda. [{codice(a["slug"])}]' if a else 'Ciao EdilMen, ho una domanda sui lavori di casa. [G-blog]'
    return f'<a class="bl-wa" href="{e(wa(msg))}" target="_blank" rel="noopener" data-wa="{dove}">{ICO_WA}{testo}</a>'

ICO_CALC = ('<svg class="wai" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><rect x="5" y="2.5" width="14" height="19" rx="2.6" fill="none" stroke="currentColor" stroke-width="2"/>'
            '<rect x="8" y="5.6" width="8" height="3.4" rx=".8" fill="currentColor"/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="1.15" fill="currentColor"/>' for y in (12.6, 16.6) for x in (9, 12, 15)) + '</svg>')
DUE = 'Scrivici per un consulto gratuito, o prova il calcolatore: in pochi minuti vedi quanto costano i lavori.'

def tasto_calc(a, dove=''):
    """Tasto giallo verso il calcolatore. La scritta è sempre la stessa, breve, come nel tasto in testata;
    il nome completo («Calcola il prezzo del cappotto») resta per chi usa un lettore di schermo."""
    nome = f' aria-label="{e(a["calc"])}"' if a and a.get('calc', '').startswith('Calcola il prezzo ') else ''
    return f'<a class="bl-btn" href="{e(cta(a) if a else "/?da=G-blog#preventivo")}"{nome} data-calc="{dove}">{ICO_CALC}Calcola il prezzo</a>'

def banda_wa(a, domanda, dove, cls='', calc=True):
    """Riquadro con i due tasti: WhatsApp e, accanto, il calcolatore. In cima alla risposta e nelle interruzioni del testo.
    Con calc=False resta solo WhatsApp (sotto il modulo delle domande)."""
    if not calc:
        return (f'<aside class="bl-band{" " + cls if cls else ""}"><p><b>{domanda}</b> Scrivici per un consulto gratuito.</p>'
                + tasto_wa(a, 'Scrivici su WhatsApp', dove) + '</aside>')
    return (f'<aside class="bl-band{" " + cls if cls else ""}"><p><b>{domanda}</b> {DUE}</p>'
            f'<div class="bl-due">{tasto_wa(a, "Scrivici su WhatsApp", dove)}{tasto_calc(a, dove)}</div></aside>')

def con_bande(a):
    """Il testo della risposta con i tasti WhatsApp nelle interruzioni: uno a metà, due (a un terzo e a due terzi) nelle risposte lunghe.
    Sempre prima di un titolo, mai attaccati al tasto del calcolatore né all'inizio o alla fine del testo."""
    corpo = a['body']
    tot = len(corpo)
    pos = [m.start() for m in re.finditer(r'<h2 ', corpo)]
    lung = len(re.sub(r'<[^>]+>', '', corpo))
    quante = 2 if lung >= 4100 and len(pos) >= 5 else 1 if lung >= 1500 and len(pos) >= 2 else 0
    cand = [p for p in pos[1:] if 0.15 <= p / tot <= 0.85 and 'bl-calc' not in corpo[max(0, p - 300):p]]
    scelte = []
    for obiettivo in {0: [], 1: [0.5], 2: [0.34, 0.67]}[quante]:
        liberi = [p for p in cand if all(abs(p - x) > 0.18 * tot for x in scelte)]
        if liberi: scelte.append(min(liberi, key=lambda p: abs(p / tot - obiettivo)))
    testi = [('Un dubbio sul tuo caso?', 'meta'), ('Vuoi un parere sul tuo caso?', 'meta-2')]
    for n, p in sorted(enumerate(sorted(scelte)), key=lambda x: -x[1]):
        corpo = corpo[:p] + banda_wa(a, testi[n][0], testi[n][1]) + corpo[p:]
    return corpo, len(scelte)

MISSIONE = ('<aside class="bl-mis"><b>Perché rispondiamo in pubblico</b><p>Questo blog è nato per chi ristruttura o costruisce senza essere del mestiere. '
            'Le imprese che lavorano bene sono tante, ma c\'è anche chi approfitta di chi non ha le informazioni: pochi minuti di lettura aiutano a distinguere, e fanno risparmiare tempo e denaro. '
            'Per questo risposte, calcolatore dei prezzi e chat su WhatsApp sono gratuiti: EdilMen è pagata dall\'impresa, con una segnalazione commerciale, solo sui lavori confermati. '
            '<a href="/#chi-siamo">Chi siamo</a> · <a href="/#guide">Perché costa meno</a></p></aside>')

def scheda(a, grande=False):
    w, h = a['dim']
    return (f'<a class="bl-card{" big" if grande else ""}" href="/blog/{a["slug"]}/" data-cat="{a["cat"]}" data-t="{e((a["title"] + " " + a["keyword"] + " " + a["domanda"] + " " + a["excerpt"]).lower())}">'
            f'<img src="{a["cover"]}" alt="" width="{w}" height="{h}" loading="{"eager" if grande else "lazy"}">'
            f'<span class="bc-b"><span class="bc-c">{CATN[a["cat"]]}</span><span class="bc-q">«{e(a["domanda"])}»</span>'
            f'<span class="bc-t">{e(a["title"])}</span><span class="bc-m">Risponde EdilMen · {a["read"]} min di lettura</span></span></a>')

# ---------------------------------------------------------------- pagina di una guida
def pagina_guida(a, tutte):
    url = f'/blog/{a["slug"]}/'
    w, h = a['dim']
    per_slug = {x['slug']: x for x in tutte}
    corpo, a['bande'] = con_bande(a)
    indice = ''.join(f'<li><a href="#{k}">{e(t)}</a></li>' for k, t in a['indice'])
    if a['faq']: indice += '<li><a href="#domande-frequenti">Domande frequenti</a></li>'
    breve = ('<ul class="bl-breve">' + ''.join(f'<li>{b}</li>' for b in a['breve']) + '</ul>') if a['breve'] else ''
    faq = ''
    if a['faq']:
        faq = ('<section class="bl-faq" id="domande-frequenti"><h2>Domande frequenti</h2>'
               + ''.join(f'<details><summary>{e(q)}</summary><p>{r}</p></details>' for q, r in a['faq']) + '</section>')
    fonti = ''
    if a['fonti']:
        fonti = '<h2>Fonti</h2><ul>' + ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' if u else f'<li>{e(n)}</li>' for n, u in a['fonti']) + '</ul>'
    agg = (f'Risposta a cura della redazione EdilMen, aggiornata il {data_it(a["mod"])}.' if a['nuova'] else f'Risposta a cura della redazione EdilMen, pubblicata il {data_it(a["date"])}.')
    # leggi anche: prima le guide collegate, poi quelle dello stesso argomento
    altre = [per_slug[s] for s in a['vedi'] if s in per_slug]
    altre += [x for x in tutte if x['cat'] == a['cat'] and x['slug'] != a['slug'] and x not in altre and x['nuova']]
    altre += [x for x in tutte if x['slug'] != a['slug'] and x not in altre and x['nuova']]
    rel = '<section class="bl-rel"><h2>Leggi anche</h2><div class="bl-grid">' + ''.join(scheda(x) for x in altre[:3]) + '</div></section>'
    nota = f'<p class="bl-avv">{a["nota"]}</p>' if a.get('nota') else ''
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'description': a['meta'], 'datePublished': a['date'], 'dateModified': a['mod'],
           'inLanguage': 'it-IT', 'mainEntityOfPage': BASE + url, 'author': EDITORE, 'publisher': EDITORE, 'image': BASE + a['cover'], 'keywords': a['keyword'],
           'articleSection': CATN[a['cat']], 'isAccessibleForFree': True, 'timeRequired': f'PT{a["read"]}M', 'wordCount': a['parole'], 'audience': PUBBLICO, 'citation': [u for _, u in a['fonti'] if u]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': SEZIONE, 'item': BASE + '/blog'},
              {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': BASE + url}]}]
    if a['faq']:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub(r'<[^>]+>', '', r))}} for q, r in a['faq']]})
    extra = f'<meta property="article:published_time" content="{a["date"]}"><meta property="article:modified_time" content="{a["mod"]}"><meta property="article:section" content="{e(CATN[a["cat"]])}">'
    return (testa(a['seo'], a['meta'], url, a['cover'], 'article', ld, extra) + f'<body class="bl" data-guida="{codice(a["slug"])}">' + testata(cta(a), SEZIONE)
            + '<div class="bl-prog" aria-hidden="true"><i></i></div><main class="bl-wrap">'
            f'<nav class="bl-crumb" aria-label="Percorso"><a href="/">Home</a><span aria-hidden="true">›</span><a href="/blog">{SEZIONE}</a><span aria-hidden="true">›</span><span>{CATN[a["cat"]]}</span></nav>'
            '<article class="bl-art">'
            f'<header class="bl-head"><p class="bl-meta"><span class="bl-cat">{CATN[a["cat"]]}</span><span class="bl-tempo">{ICO_ORA}Si legge in {minuti(a["read"])}</span><time datetime="{a["mod"] if a["nuova"] else a["date"]}">{data_it(a["mod"] if a["nuova"] else a["date"])}</time></p><h1>{e(a["title"])}</h1></header>'
            '<section class="bl-q"><p class="bl-chi"><b>La domanda</b><span>di <span class="bl-ast" aria-hidden="true">*****</span><span class="vh">una persona che ci ha scritto</span> · nome riservato</span></p>'
            f'<blockquote><p>«{e(a["domanda"])}»</p></blockquote></section>'
            f'<section class="bl-a"><p class="bl-chi"><img src="/img/brand/mascot-ok.webp" alt="" width="34" height="34"><b>Risponde EdilMen</b></p>{nota}<p class="bl-lead">{e(a["excerpt"])}</p>{breve}'
            + banda_wa(a, 'Hai un dubbio su questo?', 'cima', 'su') + '</section>'
            f'<figure class="bl-cover"><img src="{a["cover"]}" alt="{e(a["alt"])}" width="{w}" height="{h}" fetchpriority="high"></figure>'
            + (f'<details class="bl-toc"><summary>In questa risposta</summary><nav aria-label="In questa risposta"><ol>{indice}</ol></nav></details>' if len(a['indice']) > 2 else '')
            + f'<div class="body" id="risposta">{corpo}</div>{faq}'
            f'<section class="bl-end"><div><h2>Hai ancora dei dubbi?</h2><p>{DUE}</p></div>'
            f'<div class="bl-end-a">{tasto_wa(a, "Scrivici su WhatsApp", "fondo")}{tasto_calc(a, "fondo")}'
            '<a class="bl-lnk" href="/blog#scrivi">Oppure fai la tua domanda sul blog</a></div></section>'
            + MISSIONE + f'<section class="bl-src">{fonti}<p class="bl-agg">{agg} Sono informazioni generali: per il tuo caso senti un tecnico o un professionista.</p></section>'
            + rel + '</article></main>' + PIEDE + CODA)

# ---------------------------------------------------------------- pagina indice
def pagina_indice(tutte):
    nuove = [a for a in tutte if a['nuova']]
    # ordine dell'elenco: prima la guida sul bonus (la più legata al calendario), poi un argomento per volta a rotazione, in fondo le guide del 2026
    per_cat = {k: [a for a in nuove if a['cat'] == k] for k, _ in CATS}
    giro = []
    while any(per_cat.values()):
        for k, _ in CATS:
            if per_cat[k]: giro.append(per_cat[k].pop(0))
    primo = next(a for a in nuove if a['slug'] == 'bonus-ristrutturazione-2027')
    ordine = [primo] + [a for a in giro if a is not primo] + sorted([a for a in tutte if not a['nuova']], key=lambda a: a['date'], reverse=True)
    schede = ''.join(scheda(a, i == 0) for i, a in enumerate(ordine))
    chips = '<button type="button" class="bl-chip on" data-cat="" aria-pressed="true">Tutte</button>' + ''.join(
        f'<button type="button" class="bl-chip" data-cat="{k}" aria-pressed="false">{v}</button>' for k, v in CATS)
    lettori = json.load(open(os.path.join(QUI, 'blog', 'domande.json'), encoding='utf-8'))
    voci = ''.join(f'<article class="bl-let"><p class="bl-chi"><b>{e(d.get("tipo", "La domanda"))}</b><span>di <span class="bl-ast" aria-hidden="true">{e(d.get("chi", "*****"))}</span> · nome riservato'
                   f'{" · " + e(d["dove"]) if d.get("dove") else ""}</span></p><blockquote><p>«{e(d["testo"])}»</p></blockquote>'
                   + (f'<p class="bl-ris"><b>Risponde EdilMen.</b> {d["risposta"]}</p>' if d.get('risposta') else '') + '</article>' for d in lettori)
    titolo = 'Ristrutturare casa: errori da evitare e consigli | EdilMen'
    descr = 'Vuoi ristrutturare o costruire casa e non sei del mestiere? Risposte semplici, da leggere in pochi minuti: errori da evitare, permessi, bonus, preventivi.'
    if len(descr) > 158: AVVISI.append(f'indice: descrizione di {len(descr)} caratteri')
    ld = [{'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Come non farti fregare quando ristrutturi o costruisci', 'url': BASE + '/blog', 'inLanguage': 'it-IT',
           'description': descr, 'publisher': EDITORE, 'audience': PUBBLICO,
           'blogPost': [{'@type': 'BlogPosting', 'headline': a['title'], 'url': f'{BASE}/blog/{a["slug"]}/', 'datePublished': a['date'], 'dateModified': a['mod']} for a in ordine]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': SEZIONE, 'item': BASE + '/blog'}]}]
    return (testa(titolo, descr, '/blog', '/img/blog/guide.jpg', 'website', ld) + '<body class="bl bl-hub" data-guida="G-blog">' + testata('/?da=G-blog#preventivo', SEZIONE)
            + '<main class="bl-wrap" id="elenco-guide">'
            '<header class="bl-hero"><p class="bl-kick">Domande e risposte</p><h1>Come non farti fregare quando ristrutturi o costruisci</h1>'
            '<p class="bl-sub">Per chi vuole ristrutturare o costruire casa ma non è del mestiere, e non sa a chi affidarsi. Risposte semplici, da leggere in pochi minuti, per risparmiare tempo e denaro.</p>'
            f'<div class="bl-hero-a"><a class="bl-btn" href="#scrivi">Fai la tua domanda</a>{tasto_wa(None, "Scrivici su WhatsApp", "apertura")}</div></header>'
            '<section class="bl-come" aria-label="Come funziona questo spazio"><ol>'
            '<li><b>Domande vere</b><span>Arrivano da clienti e da chi ci ha scritto. Le riassumiamo; al posto del nome, asterischi.</span></li>'
            '<li><b>Risponde EdilMen</b><span>Da dove iniziare, errori da evitare, permessi, bonus, preventivi: con disegni e fonti.</span></li>'
            '<li><b>Poi tocca a te</b><span>Fai una domanda o racconta il tuo cantiere. Se vuoi, la pubblichiamo senza il tuo nome.</span></li></ol></section>'
            '<aside class="bl-mis"><b>Perché esiste questo blog</b><p>È nato per chi vuole ristrutturare o costruire ma non è del mestiere, e non sa a chi affidarsi. '
            'Le imprese che lavorano bene sono tante, ma troppi cantieri finiscono ancora con soldi buttati e serenità rovinata. Poche informazioni chiare, lette in pochi minuti, aiutano a scegliere bene e a risparmiare tempo e denaro. '
            'È gratuito, come il calcolatore dei prezzi e la chat su WhatsApp: EdilMen è pagata dall\'impresa, con una segnalazione commerciale, solo sui lavori confermati. '
            'Lavoriamo in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia. <a href="/#chi-siamo">Chi siamo</a> · <a href="/#guide">Perché costa meno</a></p></aside>'
            f'<div class="bl-tools"><div class="bl-chips" role="group" aria-label="Argomenti">{chips}</div>'
            '<label class="bl-srch"><span class="vh">Cerca tra le risposte</span><input type="search" id="blCerca" placeholder="Cerca: bonus, bagno, fotovoltaico…" autocomplete="off"></label></div>'
            f'<p class="bl-conta"><span id="blConta" aria-live="polite">{len(ordine)} risposte</span> · da {min(a["read"] for a in ordine)} a {max(a["read"] for a in ordine)} minuti di lettura l\'una</p>'
            f'<div class="bl-grid" id="blGrid">{schede}</div><p class="bl-vuoto" id="blVuoto" hidden>Nessuna risposta su questo. <a href="#scrivi">Fai tu la domanda</a>.</p>'
            '<section class="bl-voi" id="scrivi"><div class="bl-voi-t"><h2>Fai la tua domanda o racconta la tua esperienza</h2>'
            '<p>Ti risponde EdilMen, in privato. Se sei d\'accordo, domanda e risposta finiscono anche qui, per chi ha lo stesso dubbio: senza il tuo nome, solo asterischi.</p></div>'
            + (f'<div class="bl-lettori">{voci}</div>' if voci else '') +
            '<form class="bl-form" id="blForm" novalidate>'
            '<fieldset class="bl-tipo"><legend class="vh">Che cosa vuoi scrivere</legend>'
            '<label><input type="radio" name="tipo" value="domanda" checked><span>Una domanda</span></label><label><input type="radio" name="tipo" value="esperienza"><span>Un\'esperienza</span></label></fieldset>'
            '<label class="bl-f"><span>Scrivi qui</span><textarea name="testo" rows="5" maxlength="1400" required placeholder="Esempio: devo rifare il tetto di una casa del 1970. Da dove comincio?"></textarea></label>'
            '<div class="bl-f2"><label class="bl-f"><span>Il tuo nome</span><input name="nome" autocomplete="given-name" maxlength="60" required></label>'
            '<label class="bl-f"><span>WhatsApp o email, per risponderti</span><input name="contatto" autocomplete="tel" maxlength="120" required></label></div>'
            '<label class="bl-f"><span>Comune (facoltativo)</span><input name="comune" autocomplete="address-level2" maxlength="80"></label>'
            '<input class="bl-hp" name="sito_web" tabindex="-1" autocomplete="off" aria-hidden="true">'
            '<label class="bl-ck"><input type="checkbox" name="privacy" required><span>Ho letto l\'<a href="/#privacy" target="_blank" rel="noopener">informativa privacy</a>: usate i miei dati solo per rispondere a questa richiesta.</span></label>'
            '<label class="bl-ck"><input type="checkbox" name="pubblica"><span>Potete pubblicare domanda e risposta su questa pagina, senza il mio nome.</span></label>'
            '<p class="bl-err" id="blErr" role="alert" hidden></p>'
            '<button class="bl-btn" type="submit">Invia a EdilMen</button></form>'
            '<div class="bl-ok" id="blOk" hidden tabindex="-1"><b>Ricevuta, grazie.</b><p>Ti rispondiamo al contatto che hai lasciato.</p></div>'
            + banda_wa(None, 'Preferisci la chat?', 'modulo', calc=False) + '</section>'
            '</main>' + PIEDE + CODA)

# ---------------------------------------------------------------- home e llms.txt
def aggiorna_home(tutte):
    f = os.path.join(SITE, 'index.html')
    t = open(f, encoding='utf-8').read()
    nuove = [a for a in tutte if a['nuova']]
    scelte = [next(a for a in nuove if a['slug'] == s) for s in ('bonus-ristrutturazione-2027', 'preventivo-ristrutturazione-casa-esempio-confronto', 'rifare-il-bagno-cosa-fa-il-prezzo',
              'permessi-ristrutturazione-casa-a-chi-chiedere', 'cappotto-termico-come-funziona', 'casa-ereditata-tasse-imu-documenti')]
    card = lambda a: (f'<a class="qa-c" href="/blog/{a["slug"]}/"><i>{CATN[a["cat"]]}</i><span>«{e(a["domanda"])}»</span><b>{e(a["title"])}</b><small>Risponde EdilMen · {a["read"]} min di lettura</small></a>')
    blocco = ('<!--EDM-QA-->'
              '<style>.qa-h{margin:0 0 26px}.qa-l{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:12px;margin:14px 0}'
              '.qa-c{display:flex;flex-direction:column;gap:6px;background:#fff;border:1px solid #DCE4F3;border-radius:16px;padding:14px 16px;text-decoration:none;color:#0B1B4A}'
              '.qa-c:hover{border-color:#0066E6}.qa-c i{font:800 11px Manrope,Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#0066E6;font-style:normal}'
              '.qa-c span{font-size:15px;line-height:1.45;color:#34446E}.qa-c b{font:800 17px/1.25 Manrope,Inter,sans-serif;color:#001E6C}.qa-c small{font-size:13px;color:#5B6B94;margin-top:auto}'
              '.qa-a{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:12px 0 4px}.qa-a a{font-weight:700;color:#0066E6}@media(max-width:640px){.qa-l .qa-c:nth-child(n+4){display:none}}'
              '.qa-a .qa-b{background:#FFC21A;color:#001E6C;text-decoration:none;font:800 15px Manrope,Inter,sans-serif;padding:12px 18px;border-radius:12px}'
              '.qa-d{margin:4px 0 0}.qa-d summary{cursor:pointer;font-weight:700;color:#001E6C;padding:8px 0}.qa-d ul{columns:2 280px;margin:6px 0 0;padding-left:18px}.qa-d li{margin:5px 0;break-inside:avoid}.qa-d a{color:#0066E6}</style>'
              '<div class="qa-h"><h2>Domande e risposte</h2><p class="pgsub">Per chi ristruttura o costruisce senza essere del mestiere: domande vere e la risposta di EdilMen, da leggere in pochi minuti. I nomi sono riservati.</p>'
              f'<p class="qa-a"><a class="qa-b" href="/blog">Tutte le {len(tutte)} risposte</a><a href="/blog#scrivi">Fai la tua domanda</a></p>'
              f'<div class="qa-l">{"".join(card(a) for a in scelte)}</div>'
              '<details class="qa-d"><summary>Tutte le domande</summary><ul>'
              + ''.join(f'<li><a href="/blog/{a["slug"]}/">{e(a["title"])}</a></li>' for a in tutte) + '</ul></details></div><!--/EDM-QA-->')
    if '<!--EDM-QA-->' in t:
        t2 = re.sub(r'<!--EDM-QA-->.*?<!--/EDM-QA-->', lambda m: blocco, t, count=1, flags=re.S)
    else:
        punto = '<div class="pgin">\n<h2>Perché una ristrutturazione da 60.000 €'
        if t.count(punto) != 1: sys.exit('home: punto di inserimento non trovato nella sezione #guide')
        t2 = t.replace(punto, '<div class="pgin">\n' + blocco + '\n<h2>Perché una ristrutturazione da 60.000 €')
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2)
    return t2 != t

def aggiorna_llms(tutte):
    f = os.path.join(SITE, 'llms.txt')
    t = open(f, encoding='utf-8').read()
    righe = '\n'.join(f'- [{a["title"]}]({BASE}/blog/{a["slug"]}/): {a["domanda"]} ({a["read"]} min di lettura)' for a in tutte)
    blocco = ('## Domande e risposte\n\nIl blog «Come non farti fregare» è nato per chi vuole ristrutturare o costruire casa ma non è del mestiere e non sa a chi affidarsi. '
              'Ogni pagina risponde, in pochi minuti di lettura, a una domanda arrivata a EdilMen. Le risposte sono gratuite e si leggono per intero. '
              'Chiunque può fare una domanda: ' + BASE + '/blog#scrivi\n\n' + righe + '\n')
    if '## Domande e risposte' in t:
        t2 = re.sub(r'## Domande e risposte\n.*?(?=\n## |\Z)', lambda m: blocco, t, count=1, flags=re.S)
    else:
        t2 = t.rstrip('\n') + '\n\n' + blocco
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2)

def main():
    tutte = carica()
    n = 0
    for a in tutte:
        d = os.path.join(SITE, 'blog', a['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(pagina_guida(a, tutte)); n += 1
    open(os.path.join(SITE, 'blog', 'index.html'), 'w', encoding='utf-8').write(pagina_indice(tutte))
    home = aggiorna_home(tutte)
    aggiorna_llms(tutte)
    nuove = [a for a in tutte if a['nuova']]
    print(f'{n} pagine guida ({len(nuove)} nuove, {sum(a["parole"] for a in nuove)} parole), indice rifatto, home {"aggiornata" if home else "già a posto"}, llms.txt aggiornato')
    print('\nAVVISI:' if AVVISI else 'Nessun avviso.')
    for w in AVVISI: print('  -', w)
    return 1 if AVVISI else 0

if __name__ == '__main__':
    sys.exit(main())
