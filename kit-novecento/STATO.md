# Stato dei lavori (29 dicembre 2026)

Per riprendere: leggere questo file, `LEGGIMI.md` e `RIFERIMENTI.md`.

## Fatto
- Kit di oggetti, persone, pittura e scene (Febbraio, fuoco).
- Persone con scheletro e animazioni (`anima.py`), volti con carattere (`CARATTERI` in `kit/cast.py`), fazzoletti rifatti sulle foto del 1917.
- Ritratti a olio (`ritratti.py`, `kit/olio.py`).
- Sfondo dipinto della scena `notte`, con due luci, profondità e mappa per camminare.
- Dialoghi della scena (`gioco/notte.dialoghi.json`), motore (`gioco/pagina/`) e impacchettatore.
- Secondo livello, «Il ghiaccio» (23 e 24 febbraio 1917): mappa di 102 x 64 metri, folla fino a 250 persone, cosacchi, polizia sul fiume. Motore `gioco/pagina/marcia.js`, modelli da `folla.py`.

## Da fare, in ordine
1. Provare `uscita/la-notte-prima.html` su PC e telefoni veri: fluidità, leggibilità, durata.
2. Migliorare: camminata lenta da un capo all'altro, abiti ancora rigidi, sagoma tratteggiata quando Vera è coperta.
3. Capitolo successivo, dove le promesse fatte tornano come debito.
4. «Il ghiaccio»: provarlo con persone vere. La taratura del fiume (ripari, cariche, coraggio) è stata fatta solo con un giocatore automatico.

Già provato in Chromium emulato: partita fino al finale su PC (1280x800) e telefono (390x844), senza errori.

## Da controllare
- «Il ghiaccio»: fonti usate, Trockij, *Storia della rivoluzione russa*, cap. VII (con la testimonianza di Kajurov), K. Murphy sulle officine del quartiere di Vyborg, *History of the Civil War in the USSR*, vol. I. Le cifre degli scioperanti sono stime e cambiano da fonte a fonte.
- Storia: dettagli dei dialoghi, divise e abiti, date delle foto in `riferimenti/`.
- Il carattere Propaganda (usato in Laika) è gratuito solo per uso personale.

## Decisioni
- Il gioco è separato da Laika. Il rosso segna solo la scelta. Niente materiale altrui nel gioco.
- Le promesse (pane, pace, terra, potere) sono la moneta; tornano come debito nei capitoli successivi.
- MetaHuman non usato: richiede di accettare il contratto di Epic.

## Ambiente
Python 3.13 con bpy 5.3.1, numpy, opencv, scipy. Node con three 0.170.0, esbuild, gltfpack.
