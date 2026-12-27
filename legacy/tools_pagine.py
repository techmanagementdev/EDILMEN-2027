#!/usr/bin/env python3
"""Pagine nate con il modello precedente (prezzi, imprese, guide) allineate alla home nuova.

Prompt «piattaforma numero uno nel Nord-Est», 27/12/2026, pacchetto B (correzioni urgenti):
- stessa testata, stesso menu e stesso tasto della home;
- pagine prezzo: risposta in due righe, forchetta e tasto nella prima schermata;
  sotto, che cosa fa cambiare il prezzo e un esempio calcolato; in fondo data, fonte e autore;
- tolta la domanda «Perché il prezzo può scendere dopo il sopralluogo?» (HTML e dati strutturati);
- elenco imprese: niente «rating verificato» nel titolo finché i voti non ci sono;
- piè di pagina senza «il rating delle imprese edili» e senza link che reindirizzano.

Uso: python3 tools_pagine.py site   (modifica i file sul posto; si rilancia senza danni)
"""
import glob, html, json, os, re, sys, urllib.parse

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
OGGI = '27/12/2026'
WA = '393929979051'

# pagina prezzo -> pacchetto del preventivo della home (?lavoro=...)
PK = {'rifacimento-bagno': 'bagno', 'ristrutturazione-casa': 'completa', 'rinnovo-casa-senza-impianti': 'leggera',
      'pavimenti': 'pavimenti', 'tinteggiatura-casa': 'pitture', 'cartongesso': 'cartongesso'}

def deep(slug):
    if not slug: return '/#preventivo'
    if slug in PK: return '/?lavoro=' + PK[slug]
    if slug.startswith('fotovoltaico') or slug == 'batteria-fotovoltaico': return '/?lavoro=fotovoltaico'
    if slug == 'costruire-casa' or slug.endswith('casa-nuova') or slug in ('casa-grezzo-avanzato', 'scavi-fondazioni', 'tetto-casa-nuova'):
        return '/?lavoro=casa'
    return '/#preventivo'

def con_codice(url, codice):
    base, _, frag = url.partition('#')
    return base + ('&' if '?' in base else '?') + 'da=' + codice + ('#' + frag if frag else '')

def wa(testo):
    return 'https://wa.me/' + WA + '?text=' + urllib.parse.quote(testo)

def testata(cta, corrente=''):
    voci = [('/#lavori', 'Lavori'), ('/prezzi/', 'Prezzi'), ('/#sistema', 'Come funziona'), ('/#chi-siamo', 'Chi siamo'),
            ('/#guide', 'Come non farti fregare')]
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if t == corrente else ""}>{t}</a>' for h, t in voci)
    return ('<header class="em-top"><div class="em-nav">'
            '<a class="em-logo" href="/" aria-label="EdilMen.it, home"><img src="/img/brand/logo-edilmen.webp" alt="EdilMen.it" width="160" height="44"></a>'
            f'<nav class="em-links" aria-label="Principale">{nav}<a class="em-imp" href="/#aziende">Per le imprese</a></nav>'
            f'<a class="em-cta" href="{cta}">Calcola il prezzo</a></div></header>')

PIEDE = ('<footer class="ftr em-ftr"><div class="wrap"><span>EdilMen: prezzi dei lavori edili e imprese convenzionate in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia.</span>'
         '<span><a href="/prezzi/">Prezzi dei lavori</a>, <a href="/blog">Guide</a>, <a href="/imprese">Imprese</a>, <a href="/#chi-siamo">Chi siamo</a>, '
         '<a href="/#aziende">Per le imprese</a>, <a href="/app#/login">Area riservata</a>, <a href="/#privacy">Privacy</a>, <a href="/cookie">Cookie</a>, '
         '<a href="/#condizioni">Condizioni del servizio</a>, <a href="#" data-cookie>Preferenze cookie</a></span>'
         '<small class="em-soc">European Management Institute S.r.l. (business unit EdilMen), Via dei Solteri 74, 38121 Trento, C.F. e P.IVA 02604960225, PEC emi@pec.decaminada.it</small></div></footer>')

CSS = '<link rel="stylesheet" href="/css/edm-pagine.css?v=1">'

def euro(s):
    return int(re.sub(r'[^\d]', '', s.split(',')[0]))

def fmt(n):
    return f'{n:,}'.replace(',', '.') + ' €'

def togli_scendere(t):
    t = re.sub(r'<h3>Perché il prezzo può scendere dopo il sopralluogo\?</h3><p>.*?</p>', '', t, flags=re.S)
    # dati strutturati FAQPage
    def ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        def pulisci(x):
            if isinstance(x, dict):
                if x.get('@type') == 'FAQPage':
                    x['mainEntity'] = [q for q in x.get('mainEntity', []) if 'scendere' not in q.get('name', '')]
                for v in x.values(): pulisci(v)
            elif isinstance(x, list):
                for v in x: pulisci(v)
        pulisci(d)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)

def comune(t, cta, corrente):
    t = re.sub(r'<header class="(?:hdr|em-top)">.*?</header>', lambda m: testata(cta, corrente), t, count=1, flags=re.S)
    t = re.sub(r'<footer class="ftr[^"]*">.*?</footer>', lambda m: PIEDE, t, count=1, flags=re.S)
    # via la grafica scura del modello precedente: palette e animazioni ora vengono da edm-pagine.css
    t = re.sub(r'<link rel="stylesheet" href="/css/edm-(?:futuro|brand)\.css[^"]*">', '', t)
    t = re.sub(r'<script src="/js/(?:edm-futuro|passeggiata)\.js[^"]*"[^>]*></script>', '', t)
    if 'edm-pagine.css' not in t:
        t = t.replace('</head>', CSS + '</head>', 1)
    for a, b in (('href="/chi-siamo"', 'href="/#chi-siamo"'), ('href="/aziende"', 'href="/#aziende"'),
                 ('href="/privacy"', 'href="/#privacy"'), ('href="/termini"', 'href="/#condizioni"')):
        t = t.replace(a, b)
    return t

def pagina_prezzo(f, t):
    parti = f.split(os.sep)
    i = parti.index('prezzi')
    slug = parti[i + 1] if len(parti) > i + 2 else ''
    citta_slug = parti[i + 2] if len(parti) > i + 3 else ''
    codice = 'P-' + slug + ('-' + citta_slug if citta_slug else '') if slug else 'P-prezzi'
    cta = con_codice(deep(slug), codice)
    t = togli_scendere(t)
    t = t.replace('href="/#preventivo"', f'href="{cta}"')
    t = comune(t, cta, 'Prezzi')
    m = re.search(r'<section class="pz-testa">(.*?)</section>', t, flags=re.S)
    if not m:
        return t
    testa = m.group(1)
    crumb = re.search(r'<p class="crumb">.*?</p>', testa, flags=re.S).group(0)
    h1 = re.search(r'<h1>(.*?)</h1>', testa, flags=re.S).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1)
    d = re.search(r'da ([\d.]+(?:,\d+)? €) a ([\d.]+(?:,\d+)? €) ([^,]*), IVA esclusa', desc)
    lo, hi, unita = d.group(1), d.group(2), html.unescape(d.group(3))
    med = re.search(r'class="pz-medio2"><span>([^<]*)</span><b>([^<]*)</b><small>([^<]*)</small>', testa)
    luogo, medio, scen = (med.group(1), med.group(2), med.group(3)) if med else ('', '', '')
    dove = luogo.replace('Prezzo medio', '').strip()  # «a Trento» o «nel Nord-Est»
    pk = re.findall(r'<h2>(Standard|Intermedia|Premium)</h2>.*?<p class="pz-pk-p"><b>([^<]*)</b>', t, flags=re.S)
    zone = re.findall(r'<li><a href="[^"]*"[^>]*>([^<]*)</a><b>([^<]*)</b></li>', t)
    lavoro = re.sub(r'\s*(:|a [A-Z][a-zà-ù]+:|nel \d{4}).*$', '', h1).strip()
    msg = f'Ciao EdilMen, vorrei un prezzo per: {lavoro}{(" " + dove) if dove.startswith("a ") else ""}. [{codice}]'
    eroe = (f'<section class="em-hero">{crumb}<h1>{h1}</h1>'
            f'<p class="em-ans"><b>Da {lo} a {hi}</b> {html.escape(unita)}, IVA esclusa, posa compresa.'
            + (f' Caso tipico {dove if dove.startswith(("a ", "in ")) else "nel Nord-Est"}: circa <b>{medio}</b>.' if medio else '') + '</p>'
            + (f'<p class="em-scen">{scen}</p>' if scen else '')
            + f'<div class="em-acts"><a class="em-btn" href="{cta}" data-codice="{codice}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a>'
            f'<a class="em-wa" href="{wa(msg)}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div>'
            '<p class="em-mini">Prezzo indicativo dal listino EdilMen: si conferma al sopralluogo gratuito.</p></section>')
    t = t[:m.start()] + eroe + t[m.end():]
    # che cosa fa cambiare il prezzo + esempio calcolato
    righe = []
    if len(pk) == 3:
        righe.append(f'<li><b>Materiali e finiture</b>: Standard {pk[0][1]}, Intermedia {pk[1][1]}, Premium {pk[2][1]}.</li>')
    if scen:
        righe.append(f'<li><b>Misure</b>: i prezzi valgono per {scen[0].lower() + scen[1:]}. Più metri, più spesa.</li>')
    if len(zone) > 2:
        zz = sorted(zone, key=lambda z: euro(z[1]))
        righe.append(f'<li><b>Zona</b>: da {zz[0][1]} ({zz[0][0]}) a {zz[-1][1]} ({zz[-1][0]}), stesso lavoro.</li>')
    righe.append('<li><b>Stato della casa</b>: impianti, sottofondi e umidità si vedono solo al sopralluogo.</li>')
    esempio = (f'<p class="em-es"><b>Esempio</b>: {scen[0].lower() + scen[1:] if scen else lavoro}, livello Intermedio, {dove if dove.startswith(("a ", "in ")) else "nel Nord-Est"}: <b>{medio or (pk[1][1] if len(pk) == 3 else lo)}</b>.</p>')
    cambia = (f'<section class="em-cambia"><h2>Che cosa fa cambiare il prezzo</h2><ul>{"".join(righe)}</ul>{esempio}'
              f'<a class="em-btn em-btn-s" href="{cta}">Calcola il prezzo del tuo lavoro</a></section>')
    fonte = (f'<p class="em-fonte">Pagina rivista il {OGGI} dalla redazione EdilMen. Prezzi: listino EdilMen dei pacchetti standardizzati, '
             'versione 1.1, calibrato sull\'Elenco prezzi della Provincia autonoma di Trento 2026, con un coefficiente per provincia. IVA esclusa.</p>')
    t = re.sub(r'<section class="em-cambia">.*?</section>|<p class="em-fonte">.*?</p>', '', t, flags=re.S)
    t = re.sub(r'(<p class="pz-nota-p[^"]*">.*?</p>)', lambda m: cambia + m.group(1) + fonte, t, count=1, flags=re.S)
    return t

def imprese_citta(f, t):
    citta = re.search(r'<h1>Imprese edili a ([^<]*)</h1>', t)
    if citta:
        c = citta.group(1)
        t = re.sub(r'<title>[^<]*</title>', f'<title>Imprese edili a {c}: elenco e prezzi dei lavori | EdilMen</title>', t, count=1)
        n = re.search(r'Imprese edili in provincia di [^(]*\((\d+)\)', t)
        nd = f' ({n.group(1)})' if n else ''
        nuova = (f'Imprese edili in provincia di {c}{nd}, da fonti pubbliche. Prezzi dei lavori e sopralluogo gratuito '
                 'con un\'impresa convenzionata. Le valutazioni arrivano solo da lavori conclusi e verificati.')
        t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{nuova}">', t, count=1)
        t = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="Imprese edili a {c}: elenco e prezzi dei lavori">', t, count=1)
    t = re.sub(r'con il rating EdilMen: lo calcoliamo su lavori conclusi e documenti verificati\. Chiedi un preventivo: EdilMen confronta le offerte delle imprese della zona e organizza il sopralluogo gratuito\.',
               'da fonti pubbliche. Le valutazioni EdilMen arrivano solo da lavori conclusi e verificati. Calcola il prezzo: EdilMen organizza il sopralluogo gratuito con un\'impresa convenzionata.', t)
    return comune(t, con_codice('/#preventivo', 'I-' + f.split(os.sep)[-2]), '')

def elenco_imprese(t):
    t = re.sub(r'<title>Le migliori imprese edili[^<]*</title>', '<title>Imprese edili in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia: elenco e prezzi | EdilMen</title>', t)
    t = re.sub(r'content="Le migliori imprese edili[^"]*"', 'content="Imprese edili in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia: elenco e prezzi dei lavori"', t)
    return t

def main():
    n = {'prezzi': 0, 'imprese-edili': 0, 'blog': 0, 'imprese': 0}
    for f in glob.glob(os.path.join(SITE, 'prezzi', '**', 'index.html'), recursive=True):
        t = open(f, encoding='utf-8').read(); t2 = pagina_prezzo(f, t)
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n['prezzi'] += 1
    for f in glob.glob(os.path.join(SITE, 'imprese-edili', '*', 'index.html')):
        t = open(f, encoding='utf-8').read(); t2 = imprese_citta(f, t)
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n['imprese-edili'] += 1
    for f in glob.glob(os.path.join(SITE, 'blog', '**', 'index.html'), recursive=True) + glob.glob(os.path.join(SITE, 'imprese', '**', 'index.html'), recursive=True):
        t = open(f, encoding='utf-8').read(); t2 = comune(elenco_imprese(t) if f.endswith(os.path.join('imprese', 'index.html')) else t, '/#preventivo', '')
        if t2 != t:
            open(f, 'w', encoding='utf-8').write(t2); n['blog' if os.sep + 'blog' + os.sep in f else 'imprese'] += 1
    print(n)

if __name__ == '__main__':
    main()
