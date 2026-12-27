#!/usr/bin/env python3
"""Pagine nate con il modello precedente (prezzi, imprese, guide) allineate alla home nuova.

Prompt «piattaforma numero uno nel Nord-Est», 27/12/2026, pacchetto B (correzioni urgenti):
- stessa testata, stesso menu e stesso tasto della home;
- pagine prezzo: risposta in due righe, forchetta e tasto nella prima schermata;
  sotto, che cosa fa cambiare il prezzo e un esempio calcolato; in fondo data, fonte e autore;
- tolta la domanda «Perché il prezzo può scendere dopo il sopralluogo?» (HTML e dati strutturati);
- elenco imprese: niente «rating verificato» nel titolo finché i voti non ci sono;
- piè di pagina senza «il rating delle imprese edili» e senza link che reindirizzano.
Aggiornamento 27/12/2026 sera (decisione di Ermete):
- niente prezzi al metro (o al kW, al kWh...) in pagina, nella descrizione o nei dati strutturati:
  solo il totale del caso tipico, e per le proprie misure si usa il calcolatore EdilMen;
- niente nomi di imprese in pubblico: EdilMen vive della fee sui lavori, l'impresa si conosce
  all'appuntamento. Le pagine per provincia diventano pagine anonime che portano al calcolatore.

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

UNITA = re.compile(r'(?:per|al|a) (?:m²|m³|mq|metro|kWp|kWh|kW)')

def senza_metro(t, lo, hi, scen, h1, dove):
    """Toglie i prezzi per unità di misura: restano i totali del caso tipico."""
    # prezzo per unità sotto il totale di ogni pacchetto
    t = re.sub(r'(<p class="pz-pk-p"><b>[^<]*</b>)<span>[^<]*</span>', r'\1<span>caso tipico</span>', t)
    # prezzi dei materiali al metro dentro i pacchetti: «(fornitura 18-22 €/m²)»
    t = re.sub(r'\s*\((?:fornitura )?[\d.,]+(?:-[\d.,]+)? ?€ ?/ ?(?:m²|mq|m2|ml)\)', '', t)
    # descrizioni e domande frequenti: «da 142 € a 203 € per m² di facciata, IVA esclusa»
    t = re.sub(r'da [\d.]+ € a [\d.]+ € [^,<"]*, IVA esclusa', f'da {lo} a {hi} per il caso tipico, IVA esclusa', t)
    t = re.sub(r'va da [\d.]+ € a [\d.]+ € [^,<"]*, IVA esclusa', f'va da {lo} a {hi} per il caso tipico, IVA esclusa', t)
    # dati strutturati: l'offerta riporta i totali che si vedono in pagina
    def ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        def fix(x):
            if isinstance(x, dict):
                o = x.get('offers')
                if isinstance(o, dict) and o.get('@type') == 'AggregateOffer':
                    o['lowPrice'], o['highPrice'] = euro(lo), euro(hi)
                    o['description'] = 'Prezzo per il caso tipico' + (': ' + scen if scen else '') + ', IVA esclusa'
                for v in x.values(): fix(v)
            elif isinstance(x, list):
                for v in x: fix(v)
        fix(d)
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
    lo_u, hi_u, unita = d.group(1), d.group(2), html.unescape(d.group(3))
    med = re.search(r'class="pz-medio2"><span>([^<]*)</span><b>([^<]*)</b><small>([^<]*)</small>', testa)
    luogo, medio, scen = (med.group(1), med.group(2), med.group(3)) if med else ('', '', '')
    scen = re.sub(r',?\s*IVA esclusa\s*$', '', scen)
    dove = luogo.replace('Prezzo medio', '').strip()  # «a Trento» o «nel Nord-Est»
    pk = re.findall(r'<h2>(Standard|Intermedia|Premium)</h2>.*?<p class="pz-pk-p"><b>([^<]*)</b>', t, flags=re.S)
    lo, hi = (pk[0][1], pk[2][1]) if len(pk) == 3 else (lo_u, hi_u)
    t = senza_metro(t, lo, hi, scen, h1, dove)
    zone = re.findall(r'<li><a href="[^"]*"[^>]*>([^<]*)</a><b>([^<]*)</b></li>', t)
    lavoro = re.sub(r'\s*(:|a [A-Z][a-zà-ù]+:|nel \d{4}).*$', '', h1).strip()
    msg = f'Ciao EdilMen, vorrei un prezzo per: {lavoro}{(" " + dove) if dove.startswith("a ") else ""}. [{codice}]'
    eroe = (f'<section class="em-hero">{crumb}<h1>{h1}</h1>'
            f'<p class="em-ans"><b>Da {lo} a {hi}</b> per il caso tipico, IVA esclusa, posa compresa.'
            + (f' Caso tipico {dove if dove.startswith(("a ", "in ")) else "nel Nord-Est"}: circa <b>{medio}</b>.' if medio else '') + '</p>'
            + (f'<p class="em-scen">Caso tipico: {scen[0].lower() + scen[1:]}. Con le tue misure il prezzo cambia: calcolalo in 2 minuti.</p>' if scen else '')
            + f'<div class="em-acts"><a class="em-btn" href="{cta}" data-codice="{codice}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a>'
            f'<a class="em-wa" href="{wa(msg)}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div>'
            '<p class="em-mini">Prezzo indicativo dal listino EdilMen: si conferma al sopralluogo gratuito.</p></section>')
    t = re.sub(r'<section class="pz-testa">.*?</section>', lambda _: eroe, t, count=1, flags=re.S)
    # che cosa fa cambiare il prezzo + esempio calcolato
    righe = []
    if len(pk) == 3:
        righe.append(f'<li><b>Materiali e finiture</b>: Standard {pk[0][1]}, Intermedia {pk[1][1]}, Premium {pk[2][1]}.</li>')
    if scen:
        righe.append(f'<li><b>Misure</b>: i prezzi valgono per {scen[0].lower() + scen[1:]}. Con misure diverse il conto non si fa a occhio: lo fa il calcolatore, voce per voce.</li>')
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

PROV = {'trento': ('Trento', 'Trentino-Alto Adige'), 'bolzano': ('Bolzano', 'Trentino-Alto Adige'), 'verona': ('Verona', 'Veneto'),
        'vicenza': ('Vicenza', 'Veneto'), 'padova': ('Padova', 'Veneto'), 'treviso': ('Treviso', 'Veneto'), 'venezia': ('Venezia', 'Veneto'),
        'belluno': ('Belluno', 'Veneto'), 'rovigo': ('Rovigo', 'Veneto'), 'udine': ('Udine', 'Friuli Venezia Giulia'),
        'pordenone': ('Pordenone', 'Friuli Venezia Giulia'), 'gorizia': ('Gorizia', 'Friuli Venezia Giulia'), 'trieste': ('Trieste', 'Friuli Venezia Giulia')}

def testa_html(titolo, descr, canonico):
    return ('<!doctype html>\n<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
            f'<title>{titolo}</title><meta name="description" content="{descr}"><link rel="canonical" href="https://www.edilmen.it{canonico}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="EdilMen"><meta property="og:title" content="{titolo}">'
            f'<meta property="og:description" content="{descr}"><meta property="og:url" content="https://www.edilmen.it{canonico}"><meta property="og:image" content="https://www.edilmen.it/img/squadra.jpg">'
            '<link rel="stylesheet" href="/css/fonts.css"><link rel="stylesheet" href="/css/imprese.css"><link rel="stylesheet" href="/css/prezzi.css">' + CSS + '</head>')

PASSI = ('<ol class="em-passi"><li><b>Calcola il prezzo</b><span>Due minuti, dal telefono: lavoro, zona, livello delle finiture.</span></li>'
         '<li><b>Prenota il sopralluogo gratuito</b><span>Lo fa un\'impresa convenzionata della tua zona, verificata da EdilMen.</span></li>'
         '<li><b>Offerta definitiva tramite EdilMen</b><span>Paghi a stato di avanzamento dei lavori. Decidi tu.</span></li></ol>')

def lavori_citta(slug):
    out = []
    for f in sorted(glob.glob(os.path.join(SITE, 'prezzi', '*', slug, 'index.html'))):
        s = open(f, encoding='utf-8').read()
        nome = re.search(r'<p class="crumb"><a href="/prezzi/">Prezzi</a> / <a href="[^"]*">([^<]*)</a>', s)
        med = re.search(r'<p class="em-ans">.*?circa <b>([^<]*)</b>', s, flags=re.S) or re.search(r'class="pz-medio2"><span>[^<]*</span><b>([^<]*)</b>', s)
        if nome:
            out.append((nome.group(1), '/prezzi/' + f.split(os.sep)[-3] + '/' + slug + '/', med.group(1) if med else ''))
    return out

def imprese_citta(f, t):
    """Pagina per provincia senza nomi di imprese: chi cerca «impresa edile + città» arriva al calcolatore."""
    slug = f.split(os.sep)[-2]
    c, reg = PROV.get(slug, (slug.title(), ''))
    cta = con_codice('/#preventivo', 'I-' + slug)
    lav = lavori_citta(slug)
    righe = ''.join(f'<li><a href="{u}">{n}</a><b>{m}</b></li>' for n, u, m in lav)
    corpo = (f'<main><div class="wrap pz-wrap"><section class="em-hero"><p class="crumb"><a href="/imprese">Imprese</a> / {reg} / {c}</p>'
             f'<h1>Imprese edili a {c}: il prezzo prima, l\'impresa giusta dopo</h1>'
             f'<p class="em-ans">Calcola quanto costa il tuo lavoro in provincia di {c}. EdilMen lo affida a <b>un\'impresa convenzionata della zona</b>, con prezzi controllati.</p>'
             '<p class="em-scen">L\'impresa la conosci al sopralluogo gratuito: fino ad allora vede solo lavoro, comune e foto.</p>'
             f'<div class="em-acts"><a class="em-btn" href="{cta}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a>'
             f'<a class="em-wa" href="{wa("Ciao EdilMen, cerco un\'impresa edile a " + c + ". [I-" + slug + "]")}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div></section>'
             f'<section class="em-cambia"><h2>Come funziona</h2>{PASSI}</section>'
             + (f'<section class="em-cambia"><h2>Quanto costano i lavori a {c}</h2><p class="muted">Caso tipico, livello intermedio, IVA esclusa. Il tuo prezzo lo dà il calcolatore.</p><ul class="pz-prov">{righe}</ul></section>' if righe else '')
             + '<section class="em-cambia em-imp-box"><h2>Sei un\'impresa o un artigiano?</h2><p>Convenzionati: ricevi lavori della tua zona già quotati, paghi solo sui lavori che fai.</p>'
             '<a class="em-btn em-btn-s" href="/#aziende">Convenzionati con EdilMen</a></section></div></main>')
    titolo = f'Imprese edili a {c}: prezzi dei lavori e sopralluogo gratuito | EdilMen'
    descr = f'Cerchi un\'impresa edile a {c}? Calcola il prezzo del tuo lavoro e prenota il sopralluogo gratuito con un\'impresa convenzionata EdilMen della provincia.'
    return (testa_html(titolo, descr, f'/imprese-edili/{slug}') + '<body class="pz">' + testata(cta) + corpo + PIEDE
            + '<script src="/js/menu.js" defer></script><script src="/js/consenso.js" defer></script></body></html>')

def elenco_imprese(t):
    """Pagina /imprese senza elenco: le province, il calcolatore, l'invito alle imprese."""
    cta = con_codice('/#preventivo', 'I-elenco')
    gruppi = {}
    for s, (c, r) in PROV.items(): gruppi.setdefault(r, []).append(f'<li><a href="/imprese-edili/{s}">Imprese edili a {c}</a></li>')
    prov = ''.join(f'<h3>{r}</h3><ul class="em-prov">{"".join(v)}</ul>' for r, v in gruppi.items())
    corpo = ('<main><div class="wrap pz-wrap"><section class="em-hero"><h1>Imprese edili nel Nord-Est: prima il prezzo, poi l\'impresa giusta</h1>'
             '<p class="em-ans">EdilMen lavora con <b>imprese convenzionate</b> in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia. Calcola il prezzo: al sopralluogo gratuito arriva un\'impresa della tua zona.</p>'
             f'<div class="em-acts"><a class="em-btn" href="{cta}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a></div></section>'
             f'<section class="em-cambia"><h2>Come funziona</h2>{PASSI}</section><section class="em-cambia"><h2>Scegli la provincia</h2>{prov}</section>'
             '<section class="em-cambia em-imp-box"><h2>Sei un\'impresa o un artigiano?</h2><p>Convenzionati: ricevi lavori della tua zona già quotati, paghi solo sui lavori che fai.</p>'
             '<a class="em-btn em-btn-s" href="/#aziende">Convenzionati con EdilMen</a></section></div></main>')
    titolo = 'Imprese edili in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia | EdilMen'
    descr = 'Imprese edili convenzionate nel Nord-Est: calcola il prezzo del tuo lavoro e prenota il sopralluogo gratuito con un\'impresa della tua provincia.'
    return (testa_html(titolo, descr, '/imprese') + '<body class="pz">' + testata(cta) + corpo + PIEDE
            + '<script src="/js/menu.js" defer></script><script src="/js/consenso.js" defer></script></body></html>')

def indice_prezzi(t):
    """Elenco dei lavori: al posto di «da 63 € per m²» il totale del caso tipico, dalla pagina del lavoro."""
    def sost(m):
        href = m.group(1)
        f = os.path.join(SITE, href.strip('/'), 'index.html')
        if os.path.exists(f):
            s = open(f, encoding='utf-8').read()
            k = re.search(r'<h2>Standard</h2>.*?<p class="pz-pk-p"><b>([^<]*)</b>', s, flags=re.S)
            if k: return f'{m.group(0)[:m.group(0).index("<small>")]}<small>caso tipico da {k.group(1)}</small>'
        return m.group(0)[:m.group(0).index('<small>')]
    return re.sub(r'<a href="(/prezzi/[^"]+/)">[^<]*</a><small>[^<]*</small>', sost, t)

def main():
    n = {'prezzi': 0, 'imprese-edili': 0, 'blog': 0, 'imprese': 0}
    for f in glob.glob(os.path.join(SITE, 'prezzi', '**', 'index.html'), recursive=True):
        t = open(f, encoding='utf-8').read(); t2 = pagina_prezzo(f, t)
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n['prezzi'] += 1
    f = os.path.join(SITE, 'prezzi', 'index.html')
    t = open(f, encoding='utf-8').read(); t2 = indice_prezzi(t)
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2)
    for f in glob.glob(os.path.join(SITE, 'imprese-edili', '*', 'index.html')):
        t = open(f, encoding='utf-8').read(); t2 = imprese_citta(f, t)
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n['imprese-edili'] += 1
    f = os.path.join(SITE, 'imprese', 'index.html')
    t = open(f, encoding='utf-8').read(); t2 = elenco_imprese(t)
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n['imprese'] += 1
    # schede delle singole imprese: tolte dal sito (il server le porta a /imprese con 301)
    import shutil
    for d in glob.glob(os.path.join(SITE, 'imprese', '*', '')):
        shutil.rmtree(d); n['schede tolte'] = n.get('schede tolte', 0) + 1
    for f in glob.glob(os.path.join(SITE, 'blog', '**', 'index.html'), recursive=True):
        t = open(f, encoding='utf-8').read(); t2 = comune(t, '/#preventivo', '')
        if t2 != t:
            open(f, 'w', encoding='utf-8').write(t2); n['blog' if os.sep + 'blog' + os.sep in f else 'imprese'] += 1
    print(n)

if __name__ == '__main__':
    main()
