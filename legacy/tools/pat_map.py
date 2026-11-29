"""Abbina le voci elementari EdilMen (v1.1) all'Elenco Prezzi PAT 2026 (EPPAT).
tipo: 'diretta'  = stessa lavorazione e stessa unità: il prezzo PAT è confrontabile
      'composta' = somma di più voci PAT (fattore = quantità PAT per 1 unità EdilMen): confrontabile come stima
      'parziale' = la voce PAT copre solo una parte della lavorazione: solo riferimento, nessun confronto di prezzo
      voce assente = nessuna voce PAT equivalente (lavorazione d'impresa o fuori dall'elenco provinciale)
Uso: python3 pat_map.py <EPPAT_2026_Excel.xlsx> <EdilMen v1.1 xlsx> <uscita.json>"""
import json, sys, openpyxl

EPPAT, EDM, OUT = sys.argv[1:4]
MAP = {
 'V002': ('diretta',  [('B.02.10.0090.005', 1)], ''),
 'V003': ('parziale', [('B.02.10.0065.005', 1), ('B.02.10.0070.005', 1)], 'rivestimenti ceramici e intonaci sono voci PAT separate'),
 'V004': ('diretta',  [('B.02.10.0060.005', 1)], ''),
 'V005': ('parziale', [('B.02.10.0115.005', 1), ('B.02.10.0025.010', 1)], 'PAT prezza a numero sanitari e porte'),
 'V010': ('composta', [('B.06.10.0015.005', 1), ('B.15.10.0030.005', 2)], 'tavolato 8 cm + intonaco civile sui due lati'),
 'V011': ('diretta',  [('B.15.50.0010.005', 1)], ''),
 'V012': ('diretta',  [('B.15.50.0045.005', 1)], ''),
 'V013': ('parziale', [('B.15.10.0030.005', 1), ('B.33.10.0015.005', 1)], 'ripristino localizzato: si applica a una parte della superficie'),
 'V014': ('diretta',  [('B.06.20.0016.010', 1)], ''),
 'V016': ('diretta',  [('B.15.10.0030.005', 1)], ''),
 'V020': ('diretta',  [('B.18.10.0020.006', 1)], 'gres 30–60×60, finitura naturale'),
 'V021': ('diretta',  [('B.18.10.0040.005', 1)], ''),
 'V022': ('diretta',  [('B.18.40.0020.006', 1)], ''),
 'V023': ('parziale', [('B.18.20.0122.005', 1)], 'PAT ha il laminato flottante, non LVT/SPC'),
 'V030': ('composta', [('B.33.10.0025.005', 1), ('B.33.20.0010.005', 1)], 'fissativo + idropittura lavabile 2 mani'),
 'V031': ('parziale', [('B.33.10.0015.005', 1)], 'PAT: rasatura completa a stucco'),
 'V032': ('composta', [('B.33.10.0026.005', 1), ('B.33.25.0045.005', 1)], 'fissativo + pittura silossanica'),
 'V033': ('composta', [('B.02.10.0070.015', 1), ('B.15.10.0005.005', 1)], 'demolizione e rifacimento intonaco esterno'),
 'V040': ('diretta',  [('B.36.20.0014.005', 1)], 'porta tamburata laminata fino a 1,60 m²'),
 'V041': ('parziale', [('B.42.05.0030.350', 1)], 'PAT: serramento PVC a m² più quota fissa per pezzo e vetro a parte'),
 'V043': ('diretta',  [('B.36.40.0005.005', 1)], ''),
 'V050': ('composta', [('B.62.75.0110.005', .3), ('B.62.75.0020.095', .35), ('B.62.75.0020.005', .15)], 'stima su 0,8 punti/m²: luce, prese, comandi (quadro escluso)'),
 'V052': ('diretta',  [('B.62.75.0020.095', 1)], ''),
 'V054': ('parziale', [('B.62.29.0255.020', 1)], 'PAT: solo il centralino, interruttori a parte'),
 'V055': ('parziale', [('B.62.04.0120.005', 1)], 'PAT: revisione per punto di connessione'),
 'V056': ('diretta',  [('B.62.04.0020.020', 1)], ''),
 'V062': ('composta', [('B.72.54.0009.001', 1), ('B.72.54.0017.001', 1), ('B.72.54.0003.001', 1), ('B.72.54.0013.003', 1), ('B.72.54.0055.001', 1)], 'WC, bidet, lavabo, piatto 80×80 e box'),
 'V063': ('diretta',  [('B.72.52.0027.085', 1)], ''),
 'V064': ('parziale', [('B.72.44.0056.003', 1)], 'PAT: tubazione multistrato al metro'),
 'V070': ('parziale', [('B.72.92.0003.001', 1)], 'PAT ha solo pompe acqua-acqua, non aria-acqua'),
 'V071': ('diretta',  [('B.72.52.0021.003', 1)], 'interasse 15 cm con collettore'),
 'V072': ('parziale', [('B.72.91.0001.003', 1)], 'PAT: monosplit a cassetta, non a parete'),
 'V074': ('parziale', [('B.72.53.0017.001', 1)], 'PAT: solo il modulo di recupero, a pezzo'),
 'V077': ('parziale', [('B.72.08.0050.001', 1)], 'PAT: caldaie da 40 kW in su'),
 'V080': ('diretta',  [('B.33.30.0060.025', 1)], 'EPS 100 mm, ciclo finito'),
 'V081': ('diretta',  [('S.25.10.0005.030', 1)], 'in opera per sei mesi'),
 'V082': ('composta', [('B.02.10.0020.015', 1), ('B.27.15.0005.005', 1), ('B.24.50.0015.005', 1), ('B.24.90.0105.025', 1), ('B.24.50.0010.005', 1), ('B.27.15.0015.010', 3), ('B.27.50.0005.005', 1)],
          'rimozione manto, tavolato, freno vapore, isolante 100 mm, telo, listelli, tegole'),
 'V083': ('parziale', [('B.30.30.0010.010', 1)], 'PAT: canale di gronda; pluviali e scossaline sono voci separate'),
 'V084': ('parziale', [('B.24.90.0110.020', 1)], 'PAT: solo isolante minerale 100 mm, senza barriera e camminamento'),
 'V086': ('parziale', [('B.04.80.0030.003', 1)], 'PAT: linea vita al metro'),
 'V100': ('composta', [('B.02.15.0007.005', 1), ('B.02.15.0035.005', .3), ('B.02.50.0060.005', .7)], 'scavo, rinterro 30%, trasporto eccedenza 70%'),
 'V101': ('composta', [('B.04.10.0005.005', .1), ('B.04.45.0020.005', .3), ('B.04.15.0005.005', 30)], 'platea 30 cm su magrone, 30 kg/m² di armatura'),
 'V102': ('composta', [('B.06.20.0012.010', 1), ('B.24.90.0065.025', 1)], 'vespaio 20+5 cm e XPS 60 mm'),
 'V103': ('parziale', [('B.04.60.0025.005', 1)], 'PAT a m³ di muratura; EdilMen a m² costruito'),
 'V104': ('diretta',  [('B.04.70.0015.005', 1)], ''),
 'V105': ('composta', [('B.27.10.0030.005', .07), ('B.27.15.0005.005', 1), ('B.24.50.0015.005', 1), ('B.24.90.0105.025', 1.6), ('B.24.50.0010.005', 1), ('B.27.15.0015.010', 3), ('B.27.50.0005.005', 1)],
          'lamellare 0,07 m³/m², tavolato, isolante 160 mm, telo, listelli, tegole'),
 'V110': ('parziale', [('B.18.10.0220.005', 1)], 'PAT: solo i masselli, sottofondo e scavo a parte'),
 'V115': ('diretta',  [('B.02.10.0010.007', 1)], ''),
}

pat = {}
wb = openpyxl.load_workbook(EPPAT, read_only=True, data_only=True)
need = {c for v in MAP.values() for c, _ in v[1]}
art = {}
for r in wb['2026'].iter_rows(min_row=3, values_only=True):
    if not r[0]: continue
    c = str(r[0])
    if c.count('.') == 3: art[c] = r[1]
    if c in need and r[5] not in (None, ''):
        pat[c] = {'p': float(r[5]), 'u': r[3], 'b': r[1] or ''}
missing = need - set(pat)
if missing: raise SystemExit(f'codici PAT non trovati: {missing}')

edm = openpyxl.load_workbook(EDM, data_only=True)
voci = {r[0]: r for r in edm['VOCI_ELEMENTARI'].iter_rows(min_row=5, values_only=True) if r[0] and str(r[0]).startswith('V')}
out = {}
for V, (tipo, refs, nota) in MAP.items():
    rr = []
    for c, f in refs:
        a = art[c.rsplit('.', 1)[0]]
        d = pat[c]['b']
        rr.append({'c': c, 'f': f, 'p': pat[c]['p'], 'u': pat[c]['u'], 'd': (a + (' · ' + d if d else '')).strip()})
    ref = round(sum(x['p'] * x['f'] for x in rr), 2) if tipo in ('diretta', 'composta') else None
    e = voci[V]
    out[V] = {'tipo': tipo, 'refs': rr, 'pat': ref, 'nota': nota, 'edm': [e[5], e[6], e[7]]}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
for V, o in out.items():
    if o['pat']:
        s = (o['edm'][1] / o['pat'] - 1) * 100
        print(f"{V} {o['tipo']:8} EdilMen medio {o['edm'][1]:>8} · PAT {o['pat']:>9.2f} · {s:+.0f}%  {o['nota'][:50]}")
print(len(out), 'voci abbinate su', len(voci))
