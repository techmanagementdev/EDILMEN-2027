"""Genera site/js/computo-dati.js dal file Excel EdilMen v1.1 (fogli COMPOSIZIONE e VOCI_ELEMENTARI).
Uso: python3 tools_computo.py <percorso xlsx>"""
import json, sys, openpyxl

XLSX = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/5b2e36ab-EdilMen_Pacchetti_Edili_Standardizzati_2026_v1.1_definitiva_2.xlsx'
wb = openpyxl.load_workbook(XLSX, data_only=True)

# Titoli e descrizioni riscritti dove l'originale prometteva troppo o era ambiguo
TIT = {
 'V001': ('Allestimento del cantiere, protezioni e pulizia finale', 'Delimitazione dell\'area, protezione di pavimenti, scale e parti comuni, pulizia a fine lavori.'),
 'V002': ('Demolizione di pavimenti e sottofondi fino a 8 cm', 'Compresi carico, trasporto e smaltimento in impianto autorizzato con formulario rifiuti (FIR).'),
 'V003': ('Demolizione di rivestimenti e intonaci ammalorati', 'In bagno e cucina, con smaltimento in impianto autorizzato.'),
 'V004': ('Demolizione di tramezzi non portanti fino a 12 cm', 'Con calo e smaltimento delle macerie. La natura non portante si verifica al sopralluogo.'),
 'V005': ('Smontaggio di sanitari, porte e impianti esistenti', 'Con smaltimento dei materiali non riutilizzabili.'),
 'V007': ('Assistenze murarie: tracce e ripristini per gli impianti', 'Apertura e chiusura delle tracce a muro e a pavimento, ripristino pronto per le finiture.'),
 'V010': ('Tramezzi in laterizio forato', 'Spessore secondo il livello scelto, intonacati sui due lati.'),
 'V014': ('Massetto in sabbia e cemento', 'Spessore 5–6 cm, tirato a livello per la posa.'),
 'V015': ('Impermeabilizzazione della zona doccia', 'Guaina liquida o cementizia con bandelle negli angoli e sotto il piatto.'),
 'V020': ('Pavimento: fornitura e posa', 'Con colla, fughe e tagli, nel materiale del livello scelto.'),
 'V022': ('Rivestimenti a parete: fornitura e posa', 'Bagno fino a 200 cm di altezza e parete attrezzata della cucina.'),
 'V030': ('Pitture di pareti e soffitti, 2 mani', 'Con protezioni e stuccatura delle piccole fessure.'),
 'V040': ('Porte interne battenti: fornitura e posa', 'Con telaio, coprifili e maniglia.'),
 'V041': ('Serramenti esterni: fornitura e posa', 'Smontaggio dei vecchi compreso, posa con nastri e sigillature per la tenuta all\'aria e all\'acqua.'),
 'V043': ('Portoncino d\'ingresso blindato', 'Classe 3, serratura a cilindro europeo, posa compresa.'),
 'V050': ('Impianto elettrico nuovo secondo norma CEI 64-8', 'Quadro, linee, prese e punti luce (circa 0,8 punti per m²), con dichiarazione di conformità DM 37/2008.'),
 'V052': ('Punti elettrici dedicati', 'Linea e frutto per ogni punto.'),
 'V060': ('Impianto idrico e scarichi del bagno', 'Adduzione in multistrato e scarichi fino alla colonna esistente, con prova di tenuta.'),
 'V061': ('Attacchi idrici e scarico della cucina', 'Acqua calda e fredda, scarico per lavello e lavastoviglie.'),
 'V062': ('Sanitari, rubinetteria, piatto doccia e box', 'WC, bidet, lavabo con mobile base, piatto e box doccia: fornitura e posa.'),
 'V070': ('Pompa di calore aria-acqua con acqua calda sanitaria', 'Con accumulo, collegamenti, avviamento e libretto di impianto.'),
 'V081': ('Ponteggio di facciata', 'Montaggio, noleggio per la durata dei lavori e smontaggio.'),
 'V082': ('Rifacimento del tetto con isolamento', 'Rimozione del manto, tavolato, freno al vapore, isolante, ventilazione e nuovo manto. Travi principali escluse.'),
 'V086': ('Linea vita in copertura', 'Ancoraggi e linea anticaduta con documentazione di installazione.'),
 'V100': ('Scavo di sbancamento e rinterro', 'Con mezzi meccanici, compreso il trasporto delle terre in esubero. Roccia e falda escluse.'),
 'V101': ('Fondazioni in cemento armato', 'Magrone, casseri, armature e getto secondo il progetto strutturale.'),
 'V103': ('Struttura portante in elevazione', 'Muri portanti, pilastri e cordoli secondo il progetto strutturale.'),
 'V112': ('Opere edili per gli allacci alle reti', 'Scavi e tubazioni fino ai punti di consegna. Contributi e lavori dei gestori esclusi.'),
}

voci = {}
for r in wb['VOCI_ELEMENTARI'].iter_rows(min_row=5, values_only=True):
    if not r[0] or not str(r[0]).startswith('V'): continue
    t, d = TIT.get(r[0], (r[2], r[3]))
    mats = [r[8], r[9], r[10]]
    mats = None if not mats[0] or '€' in ''.join(map(str, mats)) else mats
    voci[r[0]] = {'t': t, 'd': d, 'cap': r[1], 'u': r[4], 'p': [r[5], r[6], r[7]], 'm': mats}

comp = {}
for r in wb['COMPOSIZIONE'].iter_rows(min_row=5, values_only=True):
    if r[0] and r[2] in voci and isinstance(r[5], (int, float)):
        comp.setdefault(r[0], []).append([r[2], round(r[5], 6)])

# Durata in settimane lavorative alla quantità di riferimento del catalogo (min, max, esponente di scala)
DUR = {'R01': (8, 12, .6), 'R02': (3, 5, .6), 'R03': (2, 2.5, 0), 'R04': (1, 1.6, 0), 'R05': (1.2, 2, .6), 'R06': (.8, 1.4, .6),
       'R07': (1.2, 2, .6), 'R08': (1, 1.6, 0), 'R10': (.4, .8, .5), 'R11': (1, 1.8, .6), 'R12': (1, 2, .6), 'R13': (.6, 1, 0),
       'R14': (.4, .6, 0), 'R15': (.4, .8, 0), 'R16': (4, 7, .6), 'R17': (2, 4, .6), 'R18': (.4, .8, .6), 'R19': (.4, .8, 0),
       'R20': (.2, .4, 0), 'R21': (2, 4, .6), 'R22': (1, 1.6, .6), 'R23': (.6, 1.2, .6), 'R24': (.8, 1.6, .6), 'R25': (.2, .2, 0),
       'R27': (.2, .4, 0), 'R31': (.4, .8, 0), 'R32': (.4, .8, 0), 'R33': (.6, 1, 0), 'R36': (.4, .6, 0),
       'N01': (40, 52, .5), 'N12': (2, 4, .6), 'N13': (6, 10, .6), 'N14': (24, 32, .5), 'N15': (8, 14, .6)}
ref = {}
for r in wb['CATALOGO_PACCHETTI'].iter_rows(min_row=5, values_only=True):
    if r[0] and isinstance(r[8], (int, float)): ref[r[0]] = r[6]
durate = {k: [v[0], v[1], v[2], ref.get(k, 1)] for k, v in DUR.items()}

# Fasi del cronoprogramma: capitoli in ordine di cantiere
FASI = [
 ['Cantiere e demolizioni', ['Cantiere e sicurezza', 'Demolizioni e rimozioni', 'Scavi e fondazioni']],
 ['Strutture, murature e involucro', ['Opere strutturali', 'Murature e tramezzi', 'Cartongessi', 'Involucro e coperture']],
 ['Impianti', ['Assistenze murarie', 'Impianto elettrico', 'Impianto idrico-sanitario', 'Impianto termico e clima', 'Fotovoltaico', 'Domotica']],
 ['Intonaci, massetti e impermeabilizzazioni', ['Intonaci e massetti', 'Impermeabilizzazioni']],
 ['Pavimenti, rivestimenti e serramenti', ['Pavimenti e rivestimenti', 'Serramenti']],
 ['Finiture, collaudi e consegna', ['Opere da pittore', 'Sistemazioni esterne']],
]

out = {'voci': voci, 'comp': comp, 'durate': durate, 'fasi': FASI}
js = ('/* Computo e cronoprogramma EdilMen: voci elementari e composizione dei pacchetti (listino v1.1).\n'
      '   GENERATO da tools_computo.py: non modificare a mano. */\n'
      '(function(root){root.EM_COMPUTO=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';})(typeof window!=="undefined"?window:globalThis);\n')
open('site/js/computo-dati.js', 'w').write(js)
print(len(voci), 'voci', len(comp), 'pacchetti', len(js), 'byte')
