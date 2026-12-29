#!/usr/bin/env python3
"""Disegni delle guide del blog (SVG in linea, larghi 360: si leggono sul telefono).
FIG[nome] è il disegno da richiamare nei testi con «@fig nome || didascalia».
Le classi grafiche sono in site/css/edm-blog.css (ft testo, fn blu scuro, fb azzurro, fy giallo, fs chiaro, fl linea, sn/sb/sl tratti)."""
def _n(x, y, t, cls="fn"):
    return f'<circle cx="{x}" cy="{y}" r="8" class="{cls}"/><text x="{x}" y="{y+4}" text-anchor="middle" class="ft ftw fts">{t}</text>'

def _arrow(x, y1, y2):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-6}" class="sn" stroke-width="2.5"/>'
            f'<polygon points="{x-6},{y2-7} {x+6},{y2-7} {x},{y2}" class="fn"/>')

FIG = {}
FIG["cappotto"] = ('<svg viewBox="0 0 360 230" role="img" aria-label="Sezione di un muro con cappotto: muro, collante, isolante, tassello, rasatura con rete, finitura">'
    '<text x="20" y="18" class="ft ftm">DENTRO</text><text x="282" y="18" text-anchor="end" class="ft ftm">FUORI</text>'
    '<rect x="20" y="26" width="12" height="126" class="fl"/>'
    '<rect x="32" y="26" width="100" height="126" fill="#E7D3BF"/>'
    '<g stroke="#C9AE93" stroke-width="1"><path d="M32 51h100M32 76h100M32 101h100M32 126h100M65 26v25M98 51v25M65 76v25M98 101v25M65 126v26"/></g>'
    '<rect x="132" y="26" width="14" height="126" fill="#7C8DB5"/>'
    '<rect x="146" y="26" width="100" height="126" fill="#FFE08A"/>'
    '<rect x="246" y="26" width="20" height="126" fill="#C8D2E6"/>'
    '<line x1="256" y1="29" x2="256" y2="149" stroke="#5B6B94" stroke-width="1.5" stroke-dasharray="3 3"/>'
    '<rect x="266" y="26" width="16" height="126" class="fn"/>'
    '<line x1="100" y1="100" x2="232" y2="100" stroke="#0B1B4A" stroke-width="3"/>'
    '<text x="82" y="68" text-anchor="middle" class="ft">Muro</text>'
    + _n(139, 42, 1) + _n(196, 42, 2) + '<circle cx="238" cy="100" r="9" fill="#fff" stroke="#0B1B4A" stroke-width="2"/><text x="238" y="104" text-anchor="middle" class="ft fts">3</text>'
    + _n(256, 42, 4, "fb") + '<circle cx="274" cy="42" r="8" fill="#fff"/><text x="274" y="46" text-anchor="middle" class="ft fts">5</text>'
    + _n(28, 172, 1) + '<text x="44" y="176" class="ft">Collante</text>'
    + _n(28, 194, 2) + '<text x="44" y="198" class="ft">Isolante</text>'
    + _n(28, 216, 3) + '<text x="44" y="220" class="ft">Tassello</text>'
    + _n(176, 172, 4, "fb") + '<text x="192" y="176" class="ft">Rasatura con rete</text>'
    + _n(176, 194, 5) + '<text x="192" y="198" class="ft">Finitura colorata</text>'
    '</svg>')

def _ticks():
    s = ""
    for t in range(20, 81, 10):
        x = 40 + (t - 20) * 5
        s += f'<line x1="{x}" y1="24" x2="{x}" y2="118" class="sl" stroke-width="1"/><text x="{x}" y="136" text-anchor="middle" class="ft ftm">{t}°</text>'
    return s
FIG["temperature"] = ('<svg viewBox="0 0 360 144" role="img" aria-label="Il pavimento radiante lavora con acqua a 30-35 gradi, i termosifoni a 55-70 gradi">'
    + _ticks() +
    '<text x="40" y="20" class="ft">Pavimento radiante</text><rect x="90" y="30" width="25" height="18" rx="4" class="fb"/><text x="123" y="44" class="ft ftb">30–35 °C</text>'
    '<text x="40" y="74" class="ft">Termosifoni</text><rect x="215" y="84" width="75" height="18" rx="4" class="fn"/><text x="207" y="98" text-anchor="end" class="ft ftb">55–70 °C</text>'
    '</svg>')

FIG["pdc"] = ('<svg viewBox="0 0 360 212" role="img" aria-label="La pompa di calore unisce 2-3 kWh presi dall\'aria esterna e 1 kWh di corrente e porta in casa 3-4 kWh di calore">'
    '<rect x="10" y="8" width="165" height="60" rx="10" class="fs"/><text x="24" y="33" class="ft ftb">Aria di fuori</text><text x="24" y="53" class="ft fts">2–3 kWh · gratis</text>'
    '<rect x="185" y="8" width="165" height="60" rx="10" class="fs"/><text x="199" y="33" class="ft ftb">Corrente</text><text x="199" y="53" class="ft fts">1 kWh · la paghi</text>'
    + _arrow(92, 70, 90) + _arrow(267, 70, 90) +
    '<rect x="10" y="92" width="340" height="44" rx="10" class="fn"/><text x="180" y="120" text-anchor="middle" class="ft ftb ftw" style="font-size:15px">Pompa di calore</text>'
    + _arrow(180, 138, 158) +
    '<rect x="10" y="160" width="340" height="46" rx="10" class="fy"/><text x="180" y="189" text-anchor="middle" class="ft ftb" style="font-size:15px">Calore in casa: 3–4 kWh</text>'
    '</svg>')

FIG["resa"] = ('<svg viewBox="0 0 360 116" role="img" aria-label="Un kW di pannelli produce circa 1.000 kWh l\'anno al Nord e 1.400 al Sud">'
    '<text x="10" y="34" class="ft">Nord Italia</text><rect x="110" y="18" width="144" height="24" rx="4" class="fb"/><text x="247" y="35" text-anchor="end" class="ft ftb ftw">1.000 kWh</text>'
    '<text x="10" y="72" class="ft">Sud Italia</text><rect x="110" y="56" width="201" height="24" rx="4" class="fn"/><text x="304" y="73" text-anchor="end" class="ft ftb ftw">1.400 kWh</text>'
    '<text x="10" y="106" class="ft ftm">In un anno, per ogni kW ben orientato. Dato GSE.</text>'
    '</svg>')

FIG["tetto"] = ('<svg viewBox="0 0 360 196" role="img" aria-label="Tetto condominiale visto dall\'alto: una parte usata dai tuoi pannelli, il resto lasciato agli altri condomini">'
    '<rect x="20" y="20" width="320" height="120" rx="6" fill="#fff" class="sn" stroke-width="2"/>'
    '<line x1="20" y1="80" x2="340" y2="80" class="sn" stroke-width="2"/>'
    '<text x="30" y="40" class="ft ftm">Falda nord: rende meno</text><text x="30" y="98" class="ft ftm">Falda sud</text>'
    '<rect x="30" y="104" width="92" height="28" rx="4" class="fb"/><text x="76" y="123" text-anchor="middle" class="ft ftb ftw fts">I tuoi pannelli</text>'
    '<rect x="130" y="104" width="92" height="28" rx="4" fill="#fff" class="sn" stroke-width="1.5" stroke-dasharray="5 4"/><text x="176" y="123" text-anchor="middle" class="ft fts">Un vicino</text>'
    '<rect x="230" y="104" width="100" height="28" rx="4" fill="#fff" class="sn" stroke-width="1.5" stroke-dasharray="5 4"/><text x="280" y="123" text-anchor="middle" class="ft fts">Chi arriva dopo</text>'
    '<circle cx="180" cy="170" r="11" class="fy"/><text x="198" y="175" class="ft ftb">Sud</text>'
    '</svg>')

def _rate():
    return "".join(f'<rect x="{13+i*34}" y="110" width="28" height="24" rx="5" class="fs"/><text x="{27+i*34}" y="127" text-anchor="middle" class="ft fts">{i+1}</text>' for i in range(10))
FIG["bonus"] = ('<svg viewBox="0 0 360 166" role="img" aria-label="Detrazione del 50 per cento sulla casa in cui abiti se sei proprietario, 36 per cento negli altri casi, in 10 rate annuali">'
    '<rect x="10" y="8" width="165" height="88" rx="12" class="fb"/><text x="24" y="50" class="fd ftw">50%</text><text x="24" y="70" class="ft ftb ftw fts">Casa in cui abiti</text><text x="24" y="86" class="ft ftw fts">se sei proprietario</text>'
    '<rect x="185" y="8" width="165" height="88" rx="12" class="fn"/><text x="199" y="50" class="fd ftw">36%</text><text x="199" y="70" class="ft ftb ftw fts">Tutti gli altri casi</text><text x="199" y="86" class="ft ftw fts">altre case, familiari</text>'
    + _rate() +
    '<text x="13" y="156" class="ft ftm">In 10 rate annuali · fino a 96.000 € di spesa per casa</text>'
    '</svg>')

def _tl():
    rows = [("2024", "Direttiva in vigore", "p"), ("2025", "Stop incentivi alle caldaie solo a gas", "p"),
            ("mag 2026", "Termine per recepire: Italia in ritardo", "w"), ("dic 2026", "Parere motivato UE all'Italia", "w"),
            ("2028", "Edifici pubblici nuovi a zero emissioni", "f"), ("2030", "Case nuove a zero emissioni; media −16%", "f"),
            ("2035", "Consumo medio delle case −20/22%", "f"), ("2040", "Obiettivo: uscita dalle caldaie fossili", "f"),
            ("2050", "Tutti gli edifici a zero emissioni", "f")]
    s = '<line x1="78" y1="20" x2="78" y2="276" class="sl" stroke-width="3"/>'
    for i, (a, t, k) in enumerate(rows):
        y = 20 + 32 * i
        dot = {"p": f'<circle cx="78" cy="{y}" r="7" class="fn"/>', "w": f'<circle cx="78" cy="{y}" r="7" class="fy sn" stroke-width="2"/>',
               "f": f'<circle cx="78" cy="{y}" r="6" fill="#fff" class="sb" stroke-width="2.5"/>'}[k]
        s += dot + f'<text x="66" y="{y+4}" text-anchor="end" class="ft ftb fts">{a}</text><text x="94" y="{y+4}" class="ft fts">{t}</text>'
    return s
FIG["casegreen"] = '<svg viewBox="0 0 360 294" role="img" aria-label="Le date della direttiva Case Green dal 2024 al 2050">' + _tl() + '</svg>'

def _gr():
    rows = [("Edilizia libera", "nessuna pratica", 85, "#BBD4FF"), ("CILA", "comunicazione firmata da un tecnico", 170, "#6FA4F5"),
            ("SCIA", "tecnico, anche per le strutture", 255, "var(--blue)"), ("Permesso di costruire", "lo rilascia il Comune", 340, "var(--navy)")]
    s = ""
    for i, (a, b, w, c) in enumerate(rows):
        y = 18 + 46 * i
        s += f'<text x="10" y="{y}" class="ft"><tspan class="ftb">{a}</tspan><tspan class="ftm"> · {b}</tspan></text><rect x="10" y="{y+8}" width="{w}" height="12" rx="6" style="fill:{c}"/>'
    return s
FIG["permessi"] = '<svg viewBox="0 0 360 188" role="img" aria-label="Quattro gradini: edilizia libera, CILA, SCIA, permesso di costruire">' + _gr() + '</svg>'

def _pv():
    rows = [("Demolizioni", "sì", "sì"), ("Smaltimento", "sì", "?"), ("Impianto idraulico", "sì", "sì"),
            ("Piastrelle: fornitura", "?", "sì"), ("IVA", "inclusa", "?")]
    s = ('<rect x="10" y="8" width="340" height="30" rx="6" class="fn"/><text x="20" y="28" class="ft ftb ftw fts">Voce</text>'
         '<text x="217" y="28" text-anchor="middle" class="ft ftb ftw fts">Impresa A</text><text x="307" y="28" text-anchor="middle" class="ft ftb ftw fts">Impresa B</text>')
    for i, (v, a, b) in enumerate(rows):
        y = 38 + 30 * i
        s += f'<line x1="10" y1="{y+30}" x2="350" y2="{y+30}" class="sl" stroke-width="1"/><text x="20" y="{y+20}" class="ft fts">{v}</text>'
        for x, val in ((217, a), (307, b)):
            if val == "?":
                s += f'<rect x="{x-40}" y="{y+4}" width="80" height="22" rx="5" class="fy"/><text x="{x}" y="{y+20}" text-anchor="middle" class="ft ftb fts">da chiedere</text>'
            else:
                s += f'<text x="{x}" y="{y+20}" text-anchor="middle" class="ft fts">{val}</text>'
    return s
FIG["preventivi"] = '<svg viewBox="0 0 360 194" role="img" aria-label="Tabella di confronto: stesse voci per due imprese, con le caselle da chiarire evidenziate">' + _pv() + '</svg>'

FIG["successione"] = ('<svg viewBox="0 0 360 146" role="img" aria-label="Tre imposte: successione dal 4 all\'8 per cento oltre la franchigia, ipotecaria 2 per cento, catastale 1 per cento">'
    '<rect x="10" y="8" width="108" height="88" rx="12" class="fn"/><text x="22" y="46" class="fd ftw" style="font-size:26px">4–8%</text><text x="22" y="66" class="ft ftb ftw fts">Successione</text><text x="22" y="82" class="ft ftw" style="font-size:11px">oltre la franchigia</text>'
    '<rect x="126" y="8" width="108" height="88" rx="12" class="fb"/><text x="138" y="46" class="fd ftw" style="font-size:26px">2%</text><text x="138" y="66" class="ft ftb ftw fts">Ipotecaria</text><text x="138" y="82" class="ft ftw" style="font-size:11px">minimo 200 €</text>'
    '<rect x="242" y="8" width="108" height="88" rx="12" class="fb"/><text x="254" y="46" class="fd ftw" style="font-size:26px">1%</text><text x="254" y="66" class="ft ftb ftw fts">Catastale</text><text x="254" y="82" class="ft ftw" style="font-size:11px">minimo 200 €</text>'
    '<text x="10" y="118" class="ft fts">Ipotecaria e catastale si calcolano sul valore catastale:</text>'
    '<text x="10" y="136" class="ft ftb fts">rendita × 1,05 × 110 (prima casa) oppure × 120</text>'
    '</svg>')

# ---------------------------------------------------------------- testo -> HTML
SLUGS, LINKS, WARN = set(), [], []


# Disegni aggiunti il 29/12/2026: uno per ogni guida che non ne aveva. Stesse classi grafiche dei primi dieci
# (ft testo, ftb grassetto, fts piccolo, ftm grigio, ftw bianco; fn blu scuro, fb azzurro, fy giallo, fs chiaro, fl linea).
def _t(x, y, t, c="ft", a="start"):
    an = "" if a == "start" else f' text-anchor="{a}"'
    return f'<text x="{x}" y="{y}"{an} class="{c}">{t}</text>'

def _r(x, y, w, h, c="fs", rx=8, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{c}"{extra}/>'

def _leg(voci, y0=0, cols=((14, 0), (190, 0)), passo=22, per_col=3):
    """Legenda numerata su due colonne: voci = [(numero, testo, classe del pallino)]."""
    s = ""
    for i, (n, t, c) in enumerate(voci):
        x = cols[i // per_col][0]; y = y0 + (i % per_col) * passo
        s += _n(x, y, n, c) + _t(x + 14, y + 4, t)
    return s

FIG["quadro"] = ('<svg viewBox="0 0 360 214" role="img" aria-label="Dal contatore al quadro di casa, poi linee separate per luci, prese e cucina">'
    + _r(120, 6, 120, 30, "fn") + _t(180, 26, "Contatore", "ft ftw ftb", "middle") + _arrow(180, 36, 58)
    + _r(60, 58, 240, 46, "fy") + _t(180, 78, "Quadro di casa", "ft ftb", "middle") + _t(180, 95, "salvavita e un interruttore per linea", "ft fts", "middle")
    + '<path d="M180 104v16M60 120h240" class="sn" stroke-width="2.5" fill="none"/>' + _arrow(60, 120, 142) + _arrow(180, 120, 142) + _arrow(300, 120, 142)
    + _r(10, 142, 100, 36) + _t(60, 165, "Linea luci", "ft ftb", "middle")
    + _r(130, 142, 100, 36) + _t(180, 165, "Linea prese", "ft ftb", "middle")
    + _r(250, 142, 100, 36) + _t(300, 165, "Linea cucina", "ft ftb", "middle")
    + _t(180, 202, "Se salta una linea, il resto della casa resta acceso.", "ft fts ftm", "middle") + '</svg>')

FIG["kit"] = ('<svg viewBox="0 0 360 232" role="img" aria-label="Kit fotovoltaico da balcone: pannello fissato alla ringhiera, microinverter, cavo senza prolunghe, presa dedicata">'
    + _r(0, 8, 30, 162, "fl", 0) + _r(30, 150, 236, 10, "fn", 2)
    + '<path d="M262 150V70M190 150V96M226 150V96M190 96h72" class="sn" stroke-width="3" fill="none"/>'
    + '<polygon points="270,74 326,88 326,160 270,146" class="fb"/><path d="M270 110l56 14M298 81v72" stroke="#fff" stroke-width="1.5" fill="none"/>'
    + '<path d="M262 80h8M262 140h8" class="sn" stroke-width="4"/>'
    + _r(236, 106, 24, 16, "fy", 3)
    + '<path d="M236 114C180 142 110 132 30 98" class="sn" stroke-width="2" stroke-dasharray="5 4" fill="none"/>'
    + _r(12, 86, 16, 22, "fn", 3) + '<circle cx="20" cy="93" r="2" fill="#fff"/><circle cx="20" cy="101" r="2" fill="#fff"/>'
    + _n(300, 62, 1) + _n(248, 94, 2, "fb") + _n(136, 118, 3) + _n(20, 72, 4, "fb")
    + _leg([(1, "Staffe per il vento", "fn"), (2, "Inverter: max 800 W", "fb"), (3, "Cavo senza prolunghe", "fn"), (4, "Presa dedicata", "fb")], 192, per_col=2)
    + '</svg>')

def _gradini():
    righe = [("Pitture, pavimenti, sanitari", "Nessun tecnico", "fs", ""), ("Tramezzi, nuova distribuzione", "Geometra, architetto o ingegnere", "fs", ""),
             ("Muri portanti, solai", "Ingegnere o architetto", "fy", ""), ("Edificio vincolato", "Architetto per il restauro", "fn", " ftw")]
    s = ""
    for i, (a, b, c, w) in enumerate(righe):
        x, y = 8 + i * 20, 8 + i * 48
        s += _r(x, y, 344 - i * 20, 42, c) + _t(x + 12, y + 18, a, "ft ftb" + w) + _t(x + 12, y + 34, b, "ft fts" + w)
    return s
FIG["tecnici"] = '<svg viewBox="0 0 360 200" role="img" aria-label="Più il lavoro tocca l\'edificio, più sale il tecnico richiesto: nessuno, geometra, ingegnere o architetto, architetto per i vincolati">' + _gradini() + '</svg>'

FIG["agricolo"] = ('<svg viewBox="0 0 360 226" role="img" aria-label="Casa mobile su terreno agricolo: se ci vivi o la usi e resta lì è nuova costruzione e serve il permesso; se l\'uso è temporaneo chiedi comunque al Comune">'
    + _r(50, 6, 260, 32, "fn") + _t(180, 27, "Casa mobile, casetta, container", "ft ftw ftb", "middle") + _arrow(180, 38, 60)
    + _r(40, 60, 280, 46, "fy") + _t(180, 79, "Ci vivi, la usi come deposito", "ft ftb", "middle") + _t(180, 96, "o ci lavori, e resta lì?", "ft ftb", "middle")
    + _arrow(92, 106, 134) + _arrow(268, 106, 134) + _t(104, 124, "Sì", "ft ftb") + _t(280, 124, "No", "ft ftb")
    + _r(8, 134, 168, 58) + _t(92, 153, "Nuova costruzione", "ft ftb", "middle") + _t(92, 169, "serve il permesso", "ft fts", "middle") + _t(92, 184, "di costruire", "ft fts", "middle")
    + _r(184, 134, 168, 58) + _t(268, 153, "Uso temporaneo", "ft ftb", "middle") + _t(268, 169, "poi la togli: chiedi", "ft fts", "middle") + _t(268, 184, "comunque al Comune", "ft fts", "middle")
    + _t(180, 214, "Contano l'uso e la durata, non le ruote.", "ft fts ftm", "middle") + '</svg>')

FIG["bagno"] = ('<svg viewBox="0 0 360 240" role="img" aria-label="Pianta di un bagno con i sei punti che fanno il prezzo: rivestimento, scarichi, impianti, doccia, posa, prodotti">'
    + '<rect x="70" y="12" width="220" height="140" fill="#fff" class="sn" stroke-width="5"/>'
    + '<path d="M70 47h220M70 82h220M70 117h220M114 12v140M158 12v140M202 12v140M246 12v140" class="sl" stroke-width="1" fill="none"/>'
    + _r(74, 16, 74, 74, "fs", 4) + '<path d="M74 90L148 16" class="sl" stroke-width="2"/><circle cx="111" cy="53" r="4" class="fn"/>'
    + '<ellipse cx="258" cy="46" rx="16" ry="21" fill="#fff" class="sn" stroke-width="2.5"/>' + _r(244, 16, 28, 10, "fn", 3)
    + _r(176, 122, 64, 26, "fy", 5) + '<circle cx="208" cy="135" r="7" fill="#fff"/>'
    + '<path d="M111 53V160H306M258 67V160" class="sb" stroke-width="2.5" stroke-dasharray="6 4" fill="none"/><circle cx="312" cy="160" r="7" class="fb"/>'
    + _n(180, 12, 1) + _n(258, 46, 2, "fb") + _n(312, 138, 3) + _n(92, 34, 4, "fb") + _n(180, 82, 5) + _n(226, 122, 6, "fb")
    + _leg([(1, "Rivestimento", "fn"), (2, "Scarichi", "fb"), (3, "Impianti", "fn"), (4, "Doccia", "fb"), (5, "Posa", "fn"), (6, "Prodotti", "fb")], 186, cols=((56, 0), (206, 0)))
    + '</svg>')

FIG["iceberg"] = ('<svg viewBox="0 0 360 250" role="img" aria-label="Il prezzo che ti dicono è la punta: sotto restano nove voci, dal terreno alla cucina">'
    + '<polygon points="150,62 182,12 214,62" class="fy"/>' + _t(226, 34, "Il prezzo", "ft ftb") + _t(226, 50, "che ti dicono", "ft ftb")
    + '<polygon points="40,62 320,62 350,150 262,240 98,240 10,150" class="fs"/>'
    + '<path d="M0 62h360" class="sb" stroke-width="2" stroke-dasharray="6 5"/>'
    + _t(180, 86, "Le 9 voci che restano sotto", "ft ftb", "middle")
    + "".join(_t(52, 110 + i * 22, v) for i, v in enumerate(["1 Terreno e imposte", "2 Geologia e scavi", "3 Fondazioni", "4 Allacci", "5 Contributo al Comune"]))
    + "".join(_t(198, 110 + i * 22, v) for i, v in enumerate(["6 Tecnici e collaudi", "7 Esterni", "8 IVA", "9 Cucina e arredi"]))
    + '</svg>')

FIG["lotto"] = ('<svg viewBox="0 0 360 252" role="img" aria-label="Pianta di un lotto con i sei controlli: zona e indice, distanze, pendenza e sole, accesso, allacci, vincoli">'
    + _r(0, 152, 360, 24, "fl", 0) + _t(60, 169, "strada", "ft fts ftm", "middle")
    + '<rect x="60" y="14" width="240" height="138" fill="#fff" class="sn" stroke-width="3"/>'
    + '<rect x="84" y="34" width="192" height="98" fill="none" class="sb" stroke-width="2" stroke-dasharray="6 4"/>'
    + _r(150, 54, 72, 50, "fy", 4) + _t(186, 84, "casa", "ft fts", "middle")
    + '<path d="M96 50l10 8M96 62l10 8M96 74l10 8M110 44l10 8M110 56l10 8" class="sl" stroke-width="2"/>'
    + _r(170, 132, 30, 20, "fs", 0)
    + '<path d="M246 152V110H222" class="sb" stroke-width="2.5" stroke-dasharray="4 4" fill="none"/>'
    + '<circle cx="332" cy="26" r="10" class="fy"/><path d="M332 8v6M332 38v6M314 26h6M344 26h6" stroke="#FFC21A" stroke-width="2.5"/>'
    + _n(72, 26, 1) + _n(276, 60, 2, "fb") + _n(122, 92, 3) + _n(185, 142, 4, "fb") + _n(246, 126, 5) + _n(30, 80, 6, "fb")
    + _leg([(1, "Zona e indice", "fn"), (2, "Distanze e fasce", "fb"), (3, "Pendenza e sole", "fn"), (4, "Accesso", "fb"), (5, "Allacci", "fn"), (6, "Vincoli e pericoli", "fb")], 198)
    + '</svg>')

FIG["chiavi"] = ('<svg viewBox="0 0 360 226" role="img" aria-label="Sezione di una casa prefabbricata: la casa è nel prezzo, fondazioni, allacci ed esterni sono spesso fuori">'
    + '<polygon points="56,64 146,16 236,64" class="fn"/>' + _r(68, 64, 156, 86, "fy", 0)
    + _r(96, 96, 28, 54, "fn", 2) + _r(150, 86, 46, 30, "fs", 3)
    + _t(146, 82, "La casa: nel prezzo", "ft ftb", "middle")
    + _r(56, 150, 180, 16, "fl", 0) + '<path d="M66 166l10-16M92 166l10-16M118 166l10-16M144 166l10-16M170 166l10-16M196 166l10-16M222 166l10-16" stroke="#5B6B94" stroke-width="1.5"/>'
    + '<path d="M0 150h56M236 150h124" class="sn" stroke-width="2.5"/>'
    + '<path d="M236 160h56v-10" class="sb" stroke-width="2.5" stroke-dasharray="5 4" fill="none"/>' + _r(284, 134, 16, 16, "fb", 3)
    + '<circle cx="332" cy="118" r="16" class="fs"/><path d="M332 134v16" class="sn" stroke-width="3"/>'
    + _n(40, 158, 1) + _n(262, 172, 2, "fb") + _n(332, 92, 3)
    + _n(14, 192, 1) + _t(28, 196, "Fondazioni") + _n(130, 192, 2, "fb") + _t(144, 196, "Allacci") + _n(228, 192, 3) + _t(242, 196, "Esterni")
    + _t(180, 218, "1, 2 e 3 sono spesso fuori dal «chiavi in mano».", "ft fts ftm", "middle") + '</svg>')

def _sette():
    voci = ["Si rinnova più di quanto si costruisce", "Le case nuove a zero emissioni", "La casa diventa elettrica", "Famiglie più piccole e più anziane",
            "Si sceglie dove ci sono lavoro e servizi", "Il clima entra nel progetto", "Più fabbrica, meno cantiere"]
    s = '<path d="M24 20V268" class="sl" stroke-width="4"/><polygon points="16,266 32,266 24,280" class="fn"/>'
    for i, v in enumerate(voci):
        s += _n(24, 20 + i * 38, i + 1, "fb" if i % 2 else "fn") + _t(44, 24 + i * 38, v)
    return s + _t(44, 280, "verso il 2030", "ft fts ftm")
FIG["tendenze"] = '<svg viewBox="0 0 360 288" role="img" aria-label="Le sette tendenze dell\'abitare verso il 2030, in ordine">' + _sette() + '</svg>'

FIG["casasicura"] = ('<svg viewBox="0 0 360 250" role="img" aria-label="Pianta di una casa con sei aiuti per un anziano: pulsante al polso, sensori di caduta, luci notturne, sensori di gas fumo e acqua, porta con codice, videocitofono">'
    + '<rect x="16" y="12" width="328" height="150" fill="#fff" class="sn" stroke-width="4"/>'
    + '<path d="M140 12v70M230 12v70M16 104h70M116 104h90M236 104h108" class="sn" stroke-width="3" fill="none"/>'
    + _t(34, 32, "Camera", "ft fts ftm") + _t(150, 32, "Bagno", "ft fts ftm") + _t(244, 32, "Cucina", "ft fts ftm") + _t(34, 150, "Corridoio e ingresso", "ft fts ftm")
    + _r(30, 46, 56, 40, "fs", 4) + _r(34, 50, 18, 12, "fl", 3)
    + '<path d="M86 78H102V128H220V96" class="sb" stroke-width="2.5" stroke-dasharray="5 4" fill="none"/>'
    + '<path d="M300 162h30" stroke="#fff" stroke-width="5"/><path d="M300 162a30 30 0 0 1 30-30" class="sn" stroke-width="1.5" fill="none"/>'
    + _n(58, 66, 1) + _n(185, 56, 2, "fb") + _n(118, 60, 2, "fb") + _n(160, 128, 3) + _n(290, 60, 4, "fb") + _n(316, 146, 5) + _n(266, 128, 6, "fb")
    + _leg([(1, "Pulsante al polso", "fn"), (2, "Sensori di caduta", "fb"), (3, "Luci notturne", "fn"), (4, "Gas, fumo, acqua", "fb"), (5, "Porta con codice", "fn"), (6, "Videocitofono", "fb")], 190)
    + '</svg>')

def _bande():
    righe = [("Da solo", "fy", "", ["Scarti di cucina e di giardino:", "compostiera"]),
             ("Li porti tu", "fb", " ftw", ["Calcinacci dei tuoi piccoli lavori,", "vernici, oli, batterie: centro di raccolta"]),
             ("Non da solo", "fn", " ftw", ["Amianto, calcinacci dell'impresa,", "ingombranti: ditta, impresa o Comune"])]
    s = ""
    for i, (et, c, w, tx) in enumerate(righe):
        y = 6 + i * 54
        s += _r(4, y, 352, 46, "fs") + _r(4, y, 112, 46, c) + _t(60, y + 28, et, "ft ftb" + w, "middle")
        s += _t(124, y + 20, tx[0], "ft fts") + _t(124, y + 36, tx[1], "ft fts")
    return s
FIG["rifiuti"] = '<svg viewBox="0 0 360 166" role="img" aria-label="Tre strade per i rifiuti di casa: quelli che gestisci da solo, quelli che porti al centro di raccolta, quelli per chi è autorizzato">' + _bande() + '</svg>'

def _passi():
    voci = [("Progetto dell'arredo", "decide prese, scarichi e punti luce"), ("Impianti e lavori", ""), ("Rilievo finale delle misure", ""), ("Ordine e montaggio", "")]
    s, y = "", 6
    for i, (a, b) in enumerate(voci):
        h = 46 if b else 34
        s += _r(40, y, 300, h, "fy" if i == 0 else "fs") + _n(22, y + h / 2, i + 1, "fn")
        s += _t(54, y + (19 if b else 22), a, "ft ftb") + (_t(54, y + 36, b, "ft fts") if b else "")
        if i < len(voci) - 1: s += _arrow(190, y + h, y + h + 16)
        y += h + 16
    return s
FIG["ordine"] = '<svg viewBox="0 0 360 202" role="img" aria-label="L\'ordine giusto: prima il progetto dell\'arredo, poi impianti e lavori, rilievo finale, ordine e montaggio">' + _passi() + '</svg>'

def _calendario():
    mesi = "GFMAMGLASOND"; x0, p = 132, 18.5
    s = "".join(_t(round(x0 + i * p + p / 2, 1), 16, m, "ft fts ftm", "middle") for i, m in enumerate(mesi))
    s += "".join(f'<line x1="{round(x0 + i * p, 1)}" y1="22" x2="{round(x0 + i * p, 1)}" y2="172" class="sl" stroke-width="1"/>' for i in range(13))
    righe = [("Insalate, piselli", [(2, 3)], "fb"), ("Pomodori, zucchine", [(4, 5)], "fn"), ("Radicchi, cavoli", [(6, 7)], "fb"),
             ("Spinaci, rucola", [(8, 9)], "fn"), ("Aglio e fave", [(10, 11), (0, 1)], "fy")]
    for r, (et, tratti, c) in enumerate(righe):
        y = 30 + r * 29
        s += _t(4, y + 14, et, "ft")
        for a, b in tratti:
            s += _r(round(x0 + a * p + 1, 1), y, round((b - a + 1) * p - 2, 1), 20, c, 5)
    return s + _t(180, 192, "Quando seminare o trapiantare, mese per mese.", "ft fts ftm", "middle")
FIG["calendario"] = '<svg viewBox="0 0 360 200" role="img" aria-label="Calendario dell\'orto sul balcone: insalate a marzo e aprile, pomodori a maggio e giugno, radicchi a luglio e agosto, spinaci a settembre e ottobre, aglio e fave da novembre a febbraio">' + _calendario() + '</svg>'

FIG["conto"] = ('<svg viewBox="0 0 360 168" role="img" aria-label="Il costo vero di una casa: prezzo, più lavori per migliorarne la classe energetica, più tasse, notaio e spese">'
    + _r(4, 8, 104, 50) + _t(56, 30, "Prezzo", "ft ftb", "middle") + _t(56, 46, "della casa", "ft fts", "middle")
    + _t(118, 40, "+", "ft ftb", "middle")
    + _r(128, 8, 104, 50, "fy") + _t(180, 30, "Lavori", "ft ftb", "middle") + _t(180, 46, "per la classe", "ft fts", "middle")
    + _t(242, 40, "+", "ft ftb", "middle")
    + _r(252, 8, 104, 50) + _t(304, 30, "Tasse, notaio", "ft ftb", "middle") + _t(304, 46, "e spese", "ft fts", "middle")
    + _arrow(180, 58, 84) + _r(40, 84, 280, 40, "fn") + _t(180, 109, "Il costo vero della casa", "ft ftw ftb", "middle")
    + _t(180, 150, "Confronta questo, non il prezzo dell'annuncio.", "ft fts ftm", "middle") + '</svg>')
