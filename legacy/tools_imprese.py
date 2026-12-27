#!/usr/bin/env python3
"""Niente nomi di imprese sul sito pubblico (decisione di Ermete, 27/12/2026).

EdilMen vive della fee commerciale pagata dalle imprese convenzionate: mostrare nomi e schede
permette a cliente e impresa di accordarsi senza EdilMen. Quindi:
- le 13 pagine /imprese-edili/<città> restano (intercettano «impresa edile + città») ma diventano
  anonime: prezzi dei lavori della provincia, come scegliamo le imprese convenzionate, tasto per il prezzo;
- elenco /imprese e schede /imprese/<nome> tolte dal sito: il server le porta con 301 alla pagina
  della provincia (mappa in imprese-province.json, solo slug -> città, nessun dato dell'impresa);
- /rivendica porta a «Per le imprese» della home.
Uso: python3 tools_imprese.py site
"""
import glob, html, json, os, re, shutil, sys, urllib.parse

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
SIGLA = {'TN': 'trento', 'BZ': 'bolzano', 'VR': 'verona', 'VI': 'vicenza', 'PD': 'padova', 'TV': 'treviso', 'VE': 'venezia',
         'BL': 'belluno', 'RO': 'rovigo', 'UD': 'udine', 'PN': 'pordenone', 'GO': 'gorizia', 'TS': 'trieste'}
NOME = {v: v.capitalize() for v in SIGLA.values()}
REG = {'trento': 'Trentino-Alto Adige', 'bolzano': 'Trentino-Alto Adige', 'udine': 'Friuli Venezia Giulia', 'pordenone': 'Friuli Venezia Giulia',
       'gorizia': 'Friuli Venezia Giulia', 'trieste': 'Friuli Venezia Giulia'}
WA = '393929979051'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools_pagine import testata, PIEDE, CSS  # stessa testata e piè di pagina delle pagine prezzo


def mappa_schede():
    """slug della scheda -> città della provincia (dalla sigla scritta nella scheda)."""
    m = {}
    for f in glob.glob(os.path.join(SITE, 'imprese', '*', 'index.html')):
        slug = f.split(os.sep)[-2]
        s = re.search(r'\((TN|BZ|VR|VI|PD|TV|VE|BL|RO|UD|PN|GO|TS)\)', open(f, encoding='utf-8', errors='ignore').read())
        m[slug] = SIGLA[s.group(1)] if s else ''
    return m


def prezzi_citta(c):
    righe = []
    for f in sorted(glob.glob(os.path.join(SITE, 'prezzi', '*', c, 'index.html'))):
        t = open(f, encoding='utf-8').read()
        lav = re.search(r'<p class="crumb"><a href="/prezzi/">Prezzi</a> / <a href="[^"]*">([^<]*)</a>', t)
        med = re.search(r'Caso tipico a [^:]*: circa <b>([^<]*)</b>', t)
        fx = re.search(r'<b>Da ([^<]*) a ([^<]*)</b> ([^,]*),', t)
        if lav:
            righe.append((html.unescape(lav.group(1)), '/prezzi/' + f.split(os.sep)[-3] + '/' + c + '/', med.group(1) if med else '',
                          f'da {fx.group(1)} a {fx.group(2)} {fx.group(3)}' if fx else ''))
    return righe


def pagina(c):
    n = NOME[c]
    codice = 'I-' + c
    cta = f'/?da={codice}#preventivo'
    msg = urllib.parse.quote(f'Ciao EdilMen, cerco un\'impresa edile a {n} per un lavoro. [{codice}]')
    righe = prezzi_citta(c)
    lista = ''.join(f'<li><a href="{u}">{html.escape(l)}</a><span>{html.escape(fx)}</span>{f"<b>{m}</b>" if m else ""}</li>' for l, u, m, fx in righe)
    faq = [(f'Come trovo un\'impresa edile affidabile a {n}?',
            f'Calcoli il prezzo del lavoro e prenoti il sopralluogo gratuito: EdilMen lo affida a un\'impresa convenzionata della zona. L\'impresa ha firmato la convenzione, ha mandato i documenti richiesti e lavora sui prezzi del listino EdilMen.'),
           ('Perché non vedo i nomi delle imprese?',
            'Fino al sopralluogo l\'impresa vede solo il lavoro e il comune, e tu vedi il prezzo. Nome e contatti dell\'impresa arrivano con l\'appuntamento: così il confronto resta sul prezzo e sul lavoro da fare.'),
           (f'Quanto costa un lavoro edile a {n}?',
            f'Dipende dal lavoro e dal livello delle finiture: qui sopra trovi i prezzi del listino EdilMen per la provincia di {n}, IVA esclusa. Il prezzo si conferma al sopralluogo.'),
           ('E se in zona non c\'è un\'impresa libera?', 'Te lo diciamo subito, prima di fissare il sopralluogo.')]
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Prezzi dei lavori", "item": "https://www.edilmen.it/prezzi/"},
        {"@type": "ListItem", "position": 2, "name": f"Impresa edile a {n}", "item": f"https://www.edilmen.it/imprese-edili/{c}"}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    titolo = f'Impresa edile a {n}: prezzo subito e sopralluogo gratuito | EdilMen'
    desc = f'Cerchi un\'impresa edile a {n}? Calcola il prezzo del lavoro e prenota il sopralluogo gratuito con un\'impresa convenzionata EdilMen. Prezzi dei lavori in provincia di {n}.'
    return f'''<!doctype html>
<html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<title>{titolo}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="https://www.edilmen.it/imprese-edili/{c}">
<meta property="og:type" content="website"><meta property="og:site_name" content="EdilMen"><meta property="og:locale" content="it_IT">
<meta property="og:title" content="Impresa edile a {n}: prezzo subito e sopralluogo gratuito"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="https://www.edilmen.it/imprese-edili/{c}"><meta property="og:image" content="https://www.edilmen.it/img/squadra.jpg">
<link rel="stylesheet" href="/css/fonts.css"><link rel="stylesheet" href="/css/imprese.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
{CSS}</head><body class="pz">
{testata(cta)}
<main><div class="wrap pz-wrap">
<section class="em-hero"><p class="crumb"><a href="/prezzi/">Prezzi</a> / {REG.get(c, 'Veneto')} / {n}</p>
<h1>Impresa edile a {n}: prima il prezzo, poi il sopralluogo</h1>
<p class="em-ans">Calcoli il prezzo del lavoro in 2–3 minuti e prenoti il <b>sopralluogo gratuito</b>: viene un'impresa convenzionata EdilMen della provincia di {n}.</p>
<p class="em-scen">Nome e contatti dell'impresa arrivano con l'appuntamento. Fino ad allora l'impresa vede solo il lavoro e il comune.</p>
<div class="em-acts"><a class="em-btn" href="{cta}">Calcola il tuo prezzo <span aria-hidden="true">→</span></a><a class="em-wa" href="https://wa.me/{WA}?text={msg}" target="_blank" rel="noopener">Scrivici su WhatsApp</a></div>
<p class="em-mini">Se in zona non c'è un'impresa libera, te lo diciamo prima di fissare il sopralluogo.</p></section>
<section class="em-cambia em-prov"><h2>Quanto costano i lavori a {n}</h2><ul class="em-lav">{lista}</ul>
<p class="em-fonte">Prezzi del listino EdilMen dei pacchetti standardizzati, versione 1.1, calibrato sull'Elenco prezzi della Provincia autonoma di Trento 2026, con un coefficiente per provincia. IVA esclusa. Pagina rivista il 27/12/2026 dalla redazione EdilMen.</p></section>
<section class="em-cambia"><h2>Come lavorano le imprese convenzionate</h2><ul>
<li><b>Convenzione firmata</b> con EdilMen e documenti mandati prima di ricevere lavori.</li>
<li><b>Prezzi del listino EdilMen</b>: il prezzo che vedi online è la base del sopralluogo.</li>
<li><b>Valutazioni solo da lavori veri</b>: un'impresa si valuta dopo un lavoro concluso e verificato.</li>
<li><b>Pagamenti a stato di avanzamento</b>, scritti nel contratto.</li></ul>
<a class="em-btn em-btn-s" href="{cta}">Calcola il prezzo del tuo lavoro</a></section>
<section class="em-cambia"><h2>Domande frequenti</h2>{''.join(f'<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>' for q, a in faq)}</section>
<p class="muted small">Sei un'impresa della provincia di {n}? <a href="/#aziende">Convenzionati con EdilMen</a>.</p>
</div></main>
{PIEDE}
<script src="/js/menu.js" defer></script><script src="/js/consenso.js" defer></script>
</body></html>
'''


def main():
    if os.path.isdir(os.path.join(SITE, 'imprese')) and glob.glob(os.path.join(SITE, 'imprese', '*', 'index.html')):
        m = mappa_schede()
        json.dump(m, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imprese-province.json'), 'w'), ensure_ascii=False, indent=0, sort_keys=True)
        for d in glob.glob(os.path.join(SITE, 'imprese', '*', '')):
            shutil.rmtree(d)
        for f in ('index.html',):
            p = os.path.join(SITE, 'imprese', f)
            if os.path.exists(p): os.remove(p)
        print('schede tolte:', len(m))
    for c in NOME:
        p = os.path.join(SITE, 'imprese-edili', c, 'index.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(pagina(c))
    r = os.path.join(SITE, 'rivendica')
    if os.path.isdir(r): shutil.rmtree(r)
    print('pagine provincia:', len(NOME))


if __name__ == '__main__':
    main()
