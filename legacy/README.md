# Copia identica di edilmen.it

- `site/` è la copia 1:1 del sito attuale (pagine, admin `/app`, script, stili, immagini, font), presa dal workflow **Copia edilmen.it** (`.github/workflows/mirror-edilmen.yml`). Si può rilanciare per aggiornarla.
- `manifest.json` elenca ogni percorso copiato con il suo stato e i redirect.
- `server.mjs` serve la copia: URL senza `.html` come su Netlify, redirect originali, pagina 404 originale.
- Dati: gli script usano lo **stesso database Supabase** del sito attuale (chiave pubblica in `js/config.js`), quindi login admin, richieste e modifiche sono quelli veri.
- Le funzioni `/api/*` (imprese, azienda, prezzi-reali) per ora vengono girate al sito originale.

## Blog «Come non farti fregare»: domande e risposte (dal 29/12/2026)

- Le pagine di `site/blog/` le scrive `tools_blog.py`: non si modificano a mano. Uso: `python3 tools_blog.py site`, poi `python3 tools_sitemap.py site`.
- Testi delle risposte in `blog/guide-*.txt` (il formato è spiegato in cima a `tools_blog.py`), disegni in `blog/figure_guide.py`, parole cercate da mettere in evidenza in `blog/parole.json`.
- Le otto guide del 2026 sono in `blog/guide-prima.json` (stessi testi di `site/blog.js`, che resta per l'editor dell'area admin).
- Domande ed esperienze dei lettori da pubblicare: `blog/domande.json`, un oggetto per voce con `testo`, `risposta` (HTML breve) e, facoltativi, `tipo` e `dove`. Mai nomi di persone o di imprese.
- Il modulo «Fai la tua domanda» arriva come richiesta di informazioni su `/api/lead` (vedi `lead.mjs`), con pagina «Blog · domanda» o «Blog · esperienza».
- Lo stesso script aggiorna il blocco «Domande e risposte» nella sezione `#guide` di `site/index.html` (tra `<!--EDM-QA-->` e `<!--/EDM-QA-->`) e l'elenco in `site/llms.txt`.
- Le pagine prezzo collegano la risposta del blog sullo stesso lavoro, nel riquadro «Come non farti fregare»: la tabella è `RISPOSTE` in `tools_pagine.py` (il collegamento si aggiunge una volta sola, anche sulle pagine già trasformate).
