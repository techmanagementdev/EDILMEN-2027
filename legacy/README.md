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
- Tasti WhatsApp del blog: sempre tasti verdi con l'icona (`tasto_wa`, `banda_wa`), mai link nel testo. In ogni risposta: in cima (sotto la risposta breve), nelle interruzioni del testo (`con_bande`: uno a metà, due nelle risposte lunghe, sempre prima di un titolo) e in fondo, con «Scrivici per un consulto gratuito». `data-wa` dice il punto della pagina (cima, meta, meta-2, fondo, apertura, modulo) e finisce nell'evento `contatto_whatsapp`.
- Accanto a ogni tasto WhatsApp delle risposte c'è il tasto giallo del calcolatore (`tasto_calc`): la scritta è sempre «Calcola il prezzo», come in testata; il nome completo della guida («Calcola il prezzo del cappotto», chiave `calc:`) resta come `aria-label`. `data-calc` dice il punto della pagina e finisce nell'evento `apri_calcolatore`. Sotto il modulo delle domande resta solo WhatsApp.
- Come si parla delle imprese (regola del 29/12/2026, vale per tutto il sito): mai generalizzare. Le imprese e gli artigiani validi sono tanti; ce ne sono alcuni a cui fare attenzione, e il sito aiuta a riconoscerli. Termini misurati («a cui fare attenzione», «c'è anche chi…»), nessun giudizio su tutta la categoria: chi chiede la convenzione deve riconoscersi tra le imprese serie.
