#!/usr/bin/env python3
"""Rigenera le tre mappe del sito dai file presenti (da lanciare prima di ogni rilascio).

- /sitemap.xml: home, guide, pagine di servizio. Niente indirizzi che reindirizzano
  (/aziende, /chi-siamo, /rating, /privacy, /termini, /quotatore: ora sono sezioni della home).
- /sitemap-prezzi.xml: tutte le pagine prezzo.
- /imprese/sitemap.xml: elenco, pagine per provincia e schede.
lastmod = data dell'ultima modifica del file nel repository (o oggi, se modificato e non ancora salvato).
Uso: python3 tools_sitemap.py site
"""
import datetime, os, subprocess, sys

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
BASE = 'https://www.edilmen.it'
OGGI = datetime.date.today().isoformat()
REINDIRIZZATE = {'/rivendica', '/aziende', '/chi-siamo', '/rating', '/privacy', '/termini', '/quotatore'}

def modificati():
    out = subprocess.run(['git', 'status', '--porcelain', '--', SITE], capture_output=True, text=True).stdout
    return {l[3:].strip() for l in out.splitlines()}

MOD = modificati()

def data(path):
    rel = os.path.relpath(path)
    if any(rel.endswith(m.split('legacy/', 1)[-1]) or m.endswith(rel) for m in MOD):
        return OGGI
    d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], capture_output=True, text=True).stdout.strip()
    return d or OGGI

def url_di(file):
    import re
    m = re.search(r'<link rel="canonical" href="https://www\.edilmen\.it([^"]*)"', open(file, encoding='utf-8', errors='ignore').read(4000) if False else open(file, encoding='utf-8', errors='ignore').read())
    if m: return m.group(1) or '/'
    rel = os.path.relpath(file, SITE).replace(os.sep, '/')
    if rel == 'index.html': return '/'
    rel = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
    return '/' + rel

def scrivi(nome, files, senza_barra=False):
    righe = []
    for f in sorted(files):
        u = url_di(f)
        if senza_barra and u != '/' and '<link rel="canonical"' not in open(f, encoding='utf-8', errors='ignore').read(): u = u.rstrip('/')
        if u.rstrip('/') in REINDIRIZZATE: continue
        righe.append(f'<url><loc>{BASE}{u}</loc><lastmod>{data(f)}</lastmod></url>')
    open(os.path.join(SITE, nome), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                             + '\n'.join(righe) + '\n</urlset>\n')
    return len(righe)

def indici(cartella):
    out = []
    for r, _, fs in os.walk(os.path.join(SITE, cartella)):
        if 'index.html' in fs: out.append(os.path.join(r, 'index.html'))
    return out

principali = [os.path.join(SITE, 'index.html')] + indici('blog') + [os.path.join(SITE, p, 'index.html') for p in ('cookie', 'rivendica') if os.path.exists(os.path.join(SITE, p, 'index.html'))]
blog = [f for f in principali if '/blog/' in f.replace(os.sep, '/')]
n1 = scrivi('sitemap.xml', [f for f in principali if f not in blog] + [f for f in blog], senza_barra=False)
n2 = scrivi('sitemap-prezzi.xml', indici('prezzi'))
n3 = scrivi(os.path.join('imprese', 'sitemap.xml'), indici('imprese') + indici('imprese-edili'), senza_barra=True)
print({'sitemap.xml': n1, 'sitemap-prezzi.xml': n2, 'imprese/sitemap.xml': n3})
