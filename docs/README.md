# Documenti

## Ordine di autorità

Quando due documenti dicono cose diverse vale il primo di questa lista; l'altro va corretto nella stessa PR.

1. [laika/DECISIONI.md](laika/DECISIONI.md): le decisioni del docente.
2. `games/laika/canone.json`, letto in [laika/CANONE.md](laika/CANONE.md): atti, unità, numeri, titoli, gioco di ogni unità, stato.
3. Le schede: degli episodi in [laika/atti/](laika/atti/), dei giochi in [laika/giochi/](laika/giochi/).
4. Tutto il resto.

`archivio/` non vale come istruzione: è la storia delle decisioni.

## LAIKA (`docs/laika/`)

| Documento | Che cosa dice | Quando si legge |
|---|---|---|
| [DECISIONI](laika/DECISIONI.md) | Decisioni del docente, proposte degli agenti, domande aperte | Sempre, prima di cambiare qualcosa di importante |
| [CANONE](laika/CANONE.md) | Struttura del percorso (generato) | Prima di lavorare su un'unità |
| [STATO](laika/STATO.md) | Che cosa c'è in `main` e che cosa manca, con le evidenze | All'inizio e alla fine di ogni PR |
| [PASSAGGIO](laika/PASSAGGIO.md) | Passaggio di consegne a un nuovo agente: dove siamo, come si lavora, come si verifica, che cosa resta aperto | Quando si riprende il lavoro |
| [PERCORSO](laika/PERCORSO.md) | Che cosa deve accadere allo studente, l'arco, i fili, la famiglia, le regole comuni degli atti | Per capire il progetto |
| [atti/atto-1.md](laika/atti/atto-1.md) … [atto-9.md](laika/atti/atto-9.md) | Schede degli episodi, un file per atto | Quando si costruisce un'unità di quell'atto |
| [GIOCHI](laika/GIOCHI.md) | Forme di gioco e regole comuni | Quando si progetta o si costruisce un gioco |
| [PIANO-1917](laika/PIANO-1917.md) | Gli incarichi fino al 1917, in ordine, con lo stato (generato da `piano-1917.json`; `npm run prossimo`) | Sempre, per sapere che cosa fare adesso |
| [PIANO-KIT](laika/PIANO-KIT.md) | Elementi del kit (motore, disegni, scene) da comporre con ogni unità degli Atti I–III e ordine delle PR del kit | Prima di scrivere la scheda di gioco di un'unità |
| [giochi/](laika/giochi/) | Schede di gioco approvate: [servitu](laika/giochi/servitu.md), [mir](laika/giochi/mir.md), [salario](laika/giochi/salario.md), [soviet](laika/giochi/soviet.md) | Quando si lavora su quell'unità |
| [BRAND-DESIGN](laika/BRAND-DESIGN.md) | Aspetto: font, colori, home, player, pagine | Quando si tocca home o player |
| [METODO](laika/METODO.md) | Architettura, verifiche, modelli, consegna | Quando si imposta un lavoro |
| [fonti/](laika/fonti/) | [FONTI](laika/fonti/FONTI.md) (gerarchia e uso), [MATRICE](laika/fonti/MATRICE.md) (prelievi e riscontri), [ANEDDOTI](laika/fonti/ANEDDOTI.md) (dall'atlante alla scena), [LIBRI](laika/fonti/LIBRI.md) (dove si trovano le cose) | Quando si scrive un testo storico |
| [disegni/](laika/disegni/) | Provenienza degli asset, studi originali, figure del 1917 | Quando si aggiungono disegni |
| [revisioni/](laika/revisioni/) | Revisioni didattiche (allievo finto) | Per sapere che cosa non va |
| [RIORDINO](laika/RIORDINO.md) | Il piano del riordino del 4 novembre 2026 | Finché il riordino non è finito |

## Il kit (`docs/`)

| Documento | Che cosa dice |
|---|---|
| [COMPONENTI-RIUTILIZZABILI](COMPONENTI-RIUTILIZZABILI.md) | Inventario del kit: API, applicazioni, dipendenze, limiti e priorità di riuso in altri giochi |
| [CREARE-UN-GIOCO](CREARE-UN-GIOCO.md) | Contratto dati, motore, API, unità, home di un progetto |
| [MOTION](MOTION.md) | Animazioni e sequenze |
| [RIG-AUTHORING](RIG-AUTHORING.md), [SVG-AUTHORING](SVG-AUTHORING.md) | Preparare figure e illustrazioni animabili |
| [meccaniche/](meccaniche/) | Schede di lettura dei giochi open source da cui vengono le meccaniche |
| `evidence/` | Schermate delle PR |
