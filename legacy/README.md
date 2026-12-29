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
- Dal 30/12/2026 il blog è in stile chat: la domanda è un messaggio verde a destra, EdilMen risponde a sinistra con un messaggio per titolo (`messaggi`), le domande frequenti sono coppie di messaggi, in fondo c'è la barra per scrivere la domanda (`barra_scrivi`: il tasto apre WhatsApp con il testo già pronto). Non si mettono orari, spunte o stati «online»: sono domande vere riportate in breve, non la copia di una chat. La foto di copertina non è più in pagina (resta per l'anteprima del link e nei dati strutturati).
- Modalità rapida (30/12/2026): in ogni risposta, dopo la risposta diretta c'è «Scopri di più» (`<details class="ch-piu" id="dettagli">`) che apre i dettagli; il testo resta nella pagina, anche per Google, e un link a un titolo interno lo apre da solo. Nell'elenco ogni voce mostra la domanda, l'inizio della risposta e «Scopri di più».
- Le dodici guide dentro la home (`GUIDE` in `site/index.html`) seguono lo stesso modello: `GQ` dà a ognuna la domanda, `guideCard` e `renderGuide` le disegnano come chat (classi `cq-…`, stile nel blocco `<style id="edm-chat-guide">`). Lì le domande non hanno «nome riservato»: sono scritte dai titoli.
- Modulo «Fai la tua domanda» (`/blog#scrivi`): tre campi, domanda e numero WhatsApp obbligatori, nome facoltativo (se manca arriva «Lettore del blog»). Niente caselle: una riga dice che il numero serve solo per rispondere, che si pubblica solo con il consenso e senza nome, e rimanda all'informativa privacy.
- Come si parla delle imprese (regola del 29/12/2026, vale per tutto il sito): mai generalizzare. Le imprese e gli artigiani validi sono tanti; ce ne sono alcuni a cui fare attenzione, e il sito aiuta a riconoscerli. Termini misurati («a cui fare attenzione», «c'è anche chi…»), nessun giudizio su tutta la categoria: chi chiede la convenzione deve riconoscersi tra le imprese serie.
