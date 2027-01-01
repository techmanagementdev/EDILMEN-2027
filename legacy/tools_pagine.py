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
- niente prezzi in pagina: né medi, né forchette, né al metro, nemmeno nelle descrizioni per Google
  e nei dati strutturati. Al loro posto ciò che attira verso il calcolatore EdilMen
  (gratis, sulle tue misure, sopralluogo gratuito, dati che restano a EdilMen, come non farti fregare);
Aggiornamento 27/12/2026 notte (decisione di Ermete): le guide sui prezzi spiegano solo i criteri di calcolo
e i parametri che influiscono (tools_parametri.py); poi il calcolatore, oppure WhatsApp in chat diretta,
senza numero in vista. Il prezzo «a partire da» resta nel codice ma è spento: MOSTRA_PARTENZA = True lo riaccende.
- niente nomi di imprese in pubblico: EdilMen vive della fee sui lavori, l'impresa si conosce
  all'appuntamento. Le pagine per provincia diventano pagine anonime che portano al calcolatore.

Uso: python3 tools_pagine.py site   (modifica i file sul posto; si rilancia senza danni)
"""
import glob, html, json, os, re, sys, urllib.parse
from tools_parametri import PARAMETRI, GENERICI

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
         '<a href="/#aziende">Per le imprese</a>, <a href="/#accedi">Area riservata</a>, <a href="/#privacy">Privacy</a>, <a href="/cookie">Cookie</a>, '
         '<a href="/#condizioni">Condizioni del servizio</a>, <a href="#" data-cookie>Preferenze cookie</a></span>'
         '<small class="em-soc">European Management Institute S.r.l. (business unit EdilMen), Via dei Solteri 74, 38121 Trento, C.F. e P.IVA 02604960225, PEC emi@pec.decaminada.it</small></div></footer>')

PROV = {'trento': ('Trento', 'Trentino-Alto Adige'), 'bolzano': ('Bolzano', 'Trentino-Alto Adige'), 'verona': ('Verona', 'Veneto'),
        'vicenza': ('Vicenza', 'Veneto'), 'padova': ('Padova', 'Veneto'), 'treviso': ('Treviso', 'Veneto'), 'venezia': ('Venezia', 'Veneto'),
        'belluno': ('Belluno', 'Veneto'), 'rovigo': ('Rovigo', 'Veneto'), 'udine': ('Udine', 'Friuli Venezia Giulia'),
        'pordenone': ('Pordenone', 'Friuli Venezia Giulia'), 'gorizia': ('Gorizia', 'Friuli Venezia Giulia'), 'trieste': ('Trieste', 'Friuli Venezia Giulia')}

CSS = '<link rel="stylesheet" href="/css/edm-pagine.css?v=5">'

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
    else:   # stessa versione del foglio di stile su tutte le pagine, così la cache non serve quello vecchio
        t = re.sub(r'<link rel="stylesheet" href="/css/edm-pagine\.css\?v=\d+">', CSS, t)
    for a, b in (('href="/chi-siamo"', 'href="/#chi-siamo"'), ('href="/aziende"', 'href="/#aziende"'),
                 ('href="/privacy"', 'href="/#privacy"'), ('href="/termini"', 'href="/#condizioni"')):
        t = t.replace(a, b)
    return t

MOSTRA_PARTENZA = False   # True: rimette «a partire da» (regola PAT) su pagine, pacchetti ed elenchi
SOGLIA_PICCOLI = 20000   # come lo scaglione della fee: fino a 20.000 € è un lavoro piccolo

def partenza(prezzo):
    """Prezzo «a partire da» (decisione 27/12/2026): listino EdilMen tarato sull'Elenco prezzi PAT dell'ultimo anno;
    lavori piccoli al prezzo pieno, lavori medi e grandi con il 10% in meno. Arrotondato per difetto alla decina."""
    v = euro(prezzo) if isinstance(prezzo, str) else int(prezzo)
    if v > SOGLIA_PICCOLI: v = v * 0.9
    return int(v // 10 * 10)

def nota_partenza(v):
    return ('Prezzo di partenza: listino EdilMen tarato sull\'Elenco prezzi della Provincia autonoma di Trento 2026'
            + (', con il 10% in meno per i lavori oltre 20.000 €' if v > SOGLIA_PICCOLI * 0.9 else '') + '. IVA esclusa.')

# 30/12/2026 · essenziale: sotto titolo e risposta vengono subito i tasti; l'elenco uguale su ogni pagina non c'è più
PUNTI = ''

def minus(s):
    return s[0].lower() + s[1:] if len(s) > 1 and s[1].islower() else s

def senza_prezzi(t, lavoro, dove, h1='', da=0, scen='', par=()):
    """Decisione del 27/12/2026: in pagina nessun prezzo medio, forchetta o prezzo al metro.
    Il prezzo si ottiene solo con il calcolatore, sulle misure di chi chiede."""
    t = re.sub(r'<p class="pz-pk-p"><b>([^<]*)</b>.*?</p>', lambda m: f'<p class="pz-pk-p em-da"><small>a partire da</small><b>{fmt(partenza(m.group(1)))}</b></p>' if MOSTRA_PARTENZA else '', t, flags=re.S)
    t = re.sub(r'\s*\((?:fornitura )?[\d.,]+(?:-[\d.,]+)? ?€ ?/ ?(?:m²|mq|m2|ml)\)', '', t)   # materiali al m²
    t = re.sub(r'<section id="pz-reali"[^>]*>.*?</section>', '', t, flags=re.S)          # medie dalle quotazioni caricate
    # prezzi per zona: restano i collegamenti, senza cifre
    t = re.sub(r'<h2>Prezzi per zona</h2>', '<h2>Calcola il prezzo nella tua provincia</h2>', t)
    t = re.sub(r'(<li><a href="/prezzi/[^"]*"[^>]*>[^<]*</a>)<b>[^<]*</b>(</li>)', r'\1\2', t)
    t = re.sub(r'(<li><span>[^<]*</span>)<b>[^<]*</b>(</li>)', r'\1\2', t)
    t = t.replace('Altri dettagli: cosa è compreso, prezzi per zona, domande', 'Altri dettagli: cosa è compreso, province, domande')
    risposta = ((f'A partire da {fmt(da)} IVA esclusa{(" per " + scen[0].lower() + scen[1:]) if scen else ""}. ' if da else '') +
                (f'Dipende soprattutto da: {minus(par[0][0])}; {minus(par[1][0])}; {minus(par[2][0])}. ' if len(par) > 2 else
                 'Dipende dalle misure, dal livello delle finiture e dallo stato della casa. ') +
                f'Con il calcolatore EdilMen ottieni in 2 minuti il prezzo del tuo lavoro{(" " + dove) if dove else ""}, gratis e senza impegno, '
                'con i prezzi delle imprese convenzionate; si conferma al sopralluogo gratuito.')
    t = re.sub(r'(<h3>Quanto costa[^<]*\?</h3><p>).*?(</p>)', lambda m: m.group(1) + risposta + m.group(2), t, count=1, flags=re.S)
    def ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        def fix(x):
            if isinstance(x, dict):
                if 'offers' in x:
                    if da: x['offers'] = {'@type': 'AggregateOffer', 'priceCurrency': 'EUR', 'lowPrice': da, 'description': 'Prezzo di partenza, IVA esclusa' + (': ' + scen if scen else '')}
                    else: x.pop('offers', None)
                if x.get('@type') == 'Question' and x.get('name', '').startswith('Quanto costa'):
                    x['acceptedAnswer']['text'] = risposta
                for v in x.values(): fix(v)
            elif isinstance(x, list):
                for v in x: fix(v)
        fix(d)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '</script>'
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)
    testa = re.sub(r'\s*:.*$', '', html.unescape(h1)) or lavoro
    descr = f'{testa}: quanto costa? ' + (f'A partire da {fmt(da)}. ' if da else 'Da che cosa dipende il prezzo e come si calcola. ') + 'Calcola gratis in 2 minuti il prezzo del tuo lavoro con EdilMen. Sopralluogo gratuito.'
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(descr)}">', t, count=1)
    t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(descr)}">', t, count=1)
    return t

# 29/12/2026 · dalla pagina prezzo alla risposta del blog sullo stesso lavoro (collegamento nel riquadro «Come non farti fregare»)
_R = {'cappotto': ('cappotto-termico-come-funziona', 'cappotto termico esterno o interno: come funziona e svantaggi'),
      'elettrico': ('impianto-elettrico-casa-come-funziona', 'impianto elettrico di casa: come funziona e quando è a norma'),
      'pdc': ('pompa-di-calore-come-funziona', 'pompa di calore: come funziona e cosa cambia in casa'),
      'caldo': ('riscaldamento-a-pavimento-o-termosifoni', 'riscaldamento a pavimento o termosifoni: quando conviene'),
      'fv': ('pompa-di-calore-fotovoltaico-calcolo-potenza-risparmio', 'pompa di calore e fotovoltaico: come calcolare potenza e risparmio'),
      'condominio': ('fotovoltaico-condominio-singolo-appartamento', 'fotovoltaico in condominio per il singolo appartamento'),
      'kit': ('kit-fotovoltaico-fai-da-te-come-scegliere', 'kit fotovoltaico fai da te: come scegliere senza fregature'),
      'bagno': ('rifare-il-bagno-cosa-fa-il-prezzo', 'rifare il bagno: i parametri che fanno il prezzo'),
      'preventivo': ('preventivo-ristrutturazione-casa-esempio-confronto', 'preventivo di ristrutturazione: come confrontarne due'),
      'permessi': ('permessi-ristrutturazione-casa-a-chi-chiedere', 'permessi per ristrutturare casa: a chi chiedere'),
      'costruire': ('costruire-casa-da-zero-legno-o-muratura-costi', 'costruire casa da zero: legno o muratura, i costi veri'),
      'prefabbricata': ('casa-prefabbricata-sistemi-economici-che-durano', 'casa prefabbricata in legno o cemento: i sistemi che durano'),
      'terreno': ('terreno-edificabile-cosa-controllare', 'terreno edificabile: cosa controllare prima di comprare'),
      'anziani': ('domotica-per-anziani-soluzioni-a-confronto', 'domotica per anziani: soluzioni a confronto'),
      'eredita': ('casa-ereditata-tasse-imu-documenti', 'casa ereditata: tasse, IMU e documenti')}
RISPOSTE = {'cappotto-termico': 'cappotto', 'involucro-isolato': 'cappotto', 'rifacimento-facciata': 'cappotto',
            'impianto-elettrico': 'elettrico', 'messa-a-norma-impianto-elettrico': 'elettrico', 'impianto-elettrico-casa-nuova': 'elettrico', 'domotica': 'elettrico',
            'pompa-di-calore': 'pdc', 'scaldacqua-pompa-di-calore': 'pdc', 'climatizzatori': 'pdc', 'caldaia-condensazione': 'pdc', 'riscaldamento-casa-nuova': 'caldo',
            'fotovoltaico-3-kw': 'fv', 'fotovoltaico-6-kw': 'fv', 'fotovoltaico-6-kw-batteria': 'fv', 'fotovoltaico-10-kw-batteria': 'fv', 'batteria-fotovoltaico': 'fv', 'fotovoltaico-casa-nuova': 'fv',
            'fotovoltaico-condominio-cer': 'condominio', 'fotovoltaico-balcone': 'kit', 'rifacimento-bagno': 'bagno',
            'ristrutturazione-casa': 'preventivo', 'rinnovo-casa-senza-impianti': 'preventivo', 'spostare-muri-interni': 'permessi', 'rifacimento-tetto': 'permessi',
            'costruire-casa': 'costruire', 'casa-grezzo-avanzato': 'costruire', 'ampliamento-legno': 'prefabbricata', 'scavi-fondazioni': 'terreno',
            'domotica-anziani': 'anziani', 'sgombero-casa': 'eredita'}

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
        # pagina già trasformata: si aggiunge solo, una volta, il collegamento alla risposta del blog
        if slug in RISPOSTE and f'/blog/{_R[RISPOSTE[slug]][0]}/' not in t:
            t = t.replace('e si verifica al sopralluogo.</p>', 'e si verifica al sopralluogo.'
                          f' Per capire prima di decidere: <a href="/blog/{_R[RISPOSTE[slug]][0]}/">{_R[RISPOSTE[slug]][1]}</a>.</p>', 1)
        return t
    testa = m.group(1)
    crumb = re.search(r'<p class="crumb">.*?</p>', testa, flags=re.S).group(0)
    h1 = re.search(r'<h1>(.*?)</h1>', testa, flags=re.S).group(1)
    nome = re.findall(r'<p class="crumb">.*?<a href="/prezzi/[^"]+/">([^<]*)</a>|<p class="crumb"><a href="/prezzi/">Prezzi</a> / ([^<]*)</p>', testa, flags=re.S)
    lavoro = next((a or b for a, b in nome if (a or b)), re.sub(r':.*$', '', h1)).strip()
    citta = PROV.get(citta_slug, ('', ''))[0]
    dove = f'a {citta}' if citta else ''
    std = re.search(r'<h2>Standard</h2>.*?<p class="pz-pk-p"><b>([^<]*)</b>', t, flags=re.S)
    med = re.search(r'class="pz-medio2"><span>[^<]*</span><b>[^<]*</b><small>([^<]*)</small>', testa)
    scen = re.sub(r',?\s*IVA esclusa\s*$', '', med.group(1)) if med else ''
    da = partenza(std.group(1)) if std and MOSTRA_PARTENZA else 0
    par = PARAMETRI.get(slug, GENERICI)
    t = senza_prezzi(t, lavoro, dove, h1, da, scen, par)
    msg = f'Ciao EdilMen, vorrei sapere quanto costa: {lavoro}{(" " + dove) if dove else ""}. [{codice}]'
    eroe = (f'<section class="em-hero">{crumb}<h1>{h1}</h1>'
            + (f'<p class="em-da-big"><small>a partire da</small><b>{fmt(da)}</b><span>{scen[0].upper() + scen[1:] if scen else ""}, IVA esclusa</span></p>' if da else '')
            + (f'<p class="em-ans">Il prezzo del <b>tuo</b> lavoro lo calcoli qui in <b>2 minuti</b>: sulle tue misure, con i prezzi delle imprese convenzionate{(" " + dove) if dove else " della tua zona"}.</p>' if da else
               f'<p class="em-ans">Dipende da <b>pochi parametri</b>: qui sotto trovi quali contano e come si fa il conto. Il prezzo del <b>tuo</b> lavoro lo calcoli in <b>2 minuti</b>{(", con le imprese convenzionate " + dove) if dove else ""}.</p>')
            + PUNTI +
            f'<div class="em-acts"><a class="em-btn" href="{cta}" data-codice="{codice}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a>'
            f'<a class="em-wa" href="{wa(msg)}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div></section>')
    t = re.sub(r'<section class="pz-testa">.*?</section>', lambda _: eroe, t, count=1, flags=re.S)
    criteri = ('<section class="em-cambia"><h2>Come si calcola il prezzo</h2><ol class="em-passi">'
               '<li><b>Misure</b><span>Si parte dalle quantità vere: metri, pezzi, punti. Non da una casa tipo.</span></li>'
               '<li><b>Pacchetto e livello</b><span>Le lavorazioni sono scritte prima. Scegli il livello dei materiali: Standard, Intermedio o Premium.</span></li>'
               '<li><b>Cantiere e zona</b><span>Piano, accessi, ponteggio, smaltimento. E i prezzi delle imprese della tua provincia.</span></li>'
               '<li><b>Sopralluogo</b><span>Un\'impresa convenzionata controlla le misure e conferma l\'offerta.</span></li></ol></section>')
    voci = ''.join(f'<li><b>{a}</b>: {b}</li>' for a, b in par)
    cambia = (criteri + f'<section class="em-cambia"><h2>Che cosa fa cambiare il prezzo</h2><p class="muted">{lavoro}{(" " + dove) if dove else ""}: i parametri che contano.</p><ul>{voci}</ul>'
              '<p class="em-es"><b>Come non farti fregare</b>: diffida dal preventivo basso che poi «trova sempre un imprevisto». Con EdilMen il lavoro è descritto prima, a pacchetti, e si verifica al sopralluogo.'
              + (f' Per capire prima di decidere: <a href="/blog/{_R[RISPOSTE[slug]][0]}/">{_R[RISPOSTE[slug]][1]}</a>.' if slug in RISPOSTE else '') + '</p>'
              f'<h3>Mettilo in pratica</h3><div class="em-acts2"><a class="em-btn em-btn-s" href="{cta}">Calcola il prezzo del tuo lavoro</a>'
              f'<a class="em-wa2" href="{wa(msg)}" target="_blank" rel="noopener">Oppure scrivici su WhatsApp</a></div></section>')
    fonte = (f'<p class="em-fonte">{nota_partenza(da) + " " if da else ""}Pagina rivista il {OGGI} dalla redazione EdilMen. I prezzi del calcolatore vengono dal listino EdilMen, '
             'confrontato con l\'Elenco prezzi della Provincia autonoma di Trento 2026 e adattato alla zona.</p>')
    t = re.sub(r'<section class="em-cambia">.*?</section>|<p class="em-fonte">.*?</p>', '', t, flags=re.S)
    t = re.sub(r'<p class="pz-nota-p[^"]*">.*?</p>', lambda _: cambia + fonte, t, count=1, flags=re.S)
    return t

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
        med = re.search(r'<p class="em-da-big"><small>a partire da</small><b>([^<]*)</b>', s)
        if nome:
            out.append((nome.group(1), '/prezzi/' + f.split(os.sep)[-3] + '/' + slug + '/', med.group(1) if med else ''))
    return out

def imprese_citta(f, t):
    """Pagina per provincia senza nomi di imprese: chi cerca «impresa edile + città» arriva al calcolatore."""
    slug = f.split(os.sep)[-2]
    c, reg = PROV.get(slug, (slug.title(), ''))
    cta = con_codice('/#preventivo', 'I-' + slug)
    lav = lavori_citta(slug)
    righe = ''.join(f'<li><a href="{u}">{n}{(" · da " + m) if m else ""}</a></li>' for n, u, m in lav)
    corpo = (f'<main><div class="wrap pz-wrap"><section class="em-hero"><p class="crumb"><a href="/imprese">Imprese</a> / {reg} / {c}</p>'
             f'<h1>Imprese edili a {c}: il prezzo prima, l\'impresa giusta dopo</h1>'
             f'<p class="em-ans">Calcola quanto costa il tuo lavoro in provincia di {c}. EdilMen lo affida a <b>un\'impresa convenzionata della zona</b>, con prezzi controllati.</p>'
             '<p class="em-scen">L\'impresa la conosci al sopralluogo gratuito: fino ad allora vede solo lavoro, comune e foto.</p>'
             f'<div class="em-acts"><a class="em-btn" href="{cta}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a>'
             f'<a class="em-wa" href="{wa("Ciao EdilMen, cerco un\'impresa edile a " + c + ". [I-" + slug + "]")}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div></section>'
             f'<section class="em-cambia"><h2>Come funziona</h2>{PASSI}</section>'
             + (f'<section class="em-cambia"><h2>Quanto costa il tuo lavoro a {c}</h2><p class="muted">Scegli il lavoro: il calcolatore ti dà il prezzo sulle tue misure, in 2 minuti.</p><ul class="em-prov">{righe}</ul></section>' if righe else '')
             + '<section class="em-cambia em-imp-box"><h2>Sei un\'impresa o un artigiano che lavora bene?</h2><p>Convenzionati: entri in una rete di imprese verificate, ricevi lavori della tua zona già quotati e paghi solo sui lavori che fai.</p>'
             '<div class="em-acts"><a class="em-wa" href="https://wa.me/393929979051?text=Ciao%20EdilMen%2C%20ho%20un%E2%80%99impresa%20e%20vorrei%20la%20convenzione." target="_blank" rel="noopener">Chiedi la convenzione su WhatsApp</a><a href="/#aziende">Come funziona</a></div></section></div></main>')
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
             '<section class="em-cambia em-imp-box"><h2>Sei un\'impresa o un artigiano che lavora bene?</h2><p>Convenzionati: entri in una rete di imprese verificate, ricevi lavori della tua zona già quotati e paghi solo sui lavori che fai.</p>'
             '<div class="em-acts"><a class="em-wa" href="https://wa.me/393929979051?text=Ciao%20EdilMen%2C%20ho%20un%E2%80%99impresa%20e%20vorrei%20la%20convenzione." target="_blank" rel="noopener">Chiedi la convenzione su WhatsApp</a><a href="/#aziende">Come funziona</a></div></section></div></main>')
    titolo = 'Imprese edili in Trentino-Alto Adige, Veneto e Friuli Venezia Giulia | EdilMen'
    descr = 'Imprese edili convenzionate nel Nord-Est: calcola il prezzo del tuo lavoro e prenota il sopralluogo gratuito con un\'impresa della tua provincia.'
    return (testa_html(titolo, descr, '/imprese') + '<body class="pz">' + testata(cta) + corpo + PIEDE
            + '<script src="/js/menu.js" defer></script><script src="/js/consenso.js" defer></script></body></html>')

def indice_prezzi(t):
    """Elenco dei lavori senza cifre: ogni lavoro porta alla sua pagina e al calcolatore."""
    def sost(m):
        f = os.path.join(SITE, m.group(2).strip('/'), 'index.html')
        s = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
        k = re.search(r'<p class="em-da-big"><small>a partire da</small><b>([^<]*)</b>', s)
        return m.group(1) + (f'<small>da {k.group(1)}</small>' if k else '')
    t = re.sub(r'(<a href="(/prezzi/[^"]+/)">[^<]*</a>)<small>[^<]*</small>', sost, t)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Quanto costano 52 lavori edili: come si calcola il prezzo, che cosa lo fa cambiare e il calcolatore EdilMen per avere in 2 minuti il prezzo del tuo lavoro.">', t, count=1)
    if not MOSTRA_PARTENZA:
        t = re.sub(r'<p class="pz-sub">.*?</p>', '<p class="pz-sub">Per 52 lavori, dal bagno al tetto, dal cappotto al fotovoltaico: come si calcola il prezzo e che cosa lo fa cambiare.</p>', t, count=1, flags=re.S)
        # 30/12/2026 · essenziale: titolo e una riga, poi subito l'elenco dei lavori
        t = re.sub(r'\s*<p class="pz-intro">.*?</p>', '', t, count=1, flags=re.S)
        t = re.sub(r'\s*<ul class="pz-badge">.*?</ul>', '', t, count=1, flags=re.S)
        t = t.replace('Prezzi reali dalla community</li>', 'Calcolatore gratuito</li>')
    return t

def guida_blog(f, t):
    """Guide del blog: in fondo il calcolatore (con il codice della guida) oppure WhatsApp in chat diretta, senza numero in vista."""
    slug = f.split(os.sep)[-2]
    if slug == 'blog' or '<div class="cta">' not in t:
        return t
    codice = 'G-' + slug[:40]
    t = t.replace('<a class="btn btn-orange" href="/#preventivo">Calcola il prezzo</a>', f'<a class="btn btn-orange" href="{con_codice("/#preventivo", codice)}">Calcola il prezzo</a>')
    if 'class="em-gwa"' not in t:
        link = wa(f'Ciao EdilMen, ho letto una vostra guida e vorrei un prezzo per i miei lavori. [{codice}]')
        t = re.sub(r'(<div class="cta">.*?<p>.*?)(</p>)', lambda m: m.group(1) + f' <a class="em-gwa" href="{link}" target="_blank" rel="noopener">Oppure scrivici su WhatsApp</a>' + m.group(2), t, count=1, flags=re.S)
    return t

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
        t = open(f, encoding='utf-8').read()
        if 'edm-blog.css' in t: continue   # pagine del blog: le scrive per intero tools_blog.py (29/12/2026)
        t2 = guida_blog(f, comune(t, '/#preventivo', ''))
        if t2 != t:
            open(f, 'w', encoding='utf-8').write(t2); n['blog' if os.sep + 'blog' + os.sep in f else 'imprese'] += 1
    print(n)

if __name__ == '__main__':
    main()
