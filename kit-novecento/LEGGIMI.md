# Kit Novecento (prova)

Asset isometrici fatti di parametri, non di immagini fisse. Nessun materiale preso da altri giochi: Defilade e Disco Elysium sono solo riferimenti di stile.

| Voglio | Cambio |
|---|---|
| un'altra epoca o città | un tema in `kit/temi.json` (`_base` eredita il resto) |
| un edificio diverso | parametri di `edificio`: `campate`, `piani`, `alt`, `muro`, `terra`, `tetto` (`falda`, `sega`, `piano`), `insegna`, `lesene`, `arco` |
| lo stesso edificio in un altro stato | `danni` da 0 a 1, `cantiere`, `luci`, `neve` |
| una barricata o binari che si fanno e disfano | `barricata.alt`, `binari.tolti` |
| un personaggio nuovo | una riga in `RUOLI` o in `POSE` (`kit/figure.py`), oppure un colore al volo: `"capo": "rosso"` |
| una scena nuova | un file JSON in `scene/` |
| più o meno pittura | `pittura.forza` nella scena (0,6 leggera, 1 pesante) |

## Comandi
```
python disegna.py scene/febbraio.json --largo 2400          # scena: render, maschera, dipinto
python disegna.py scene/febbraio.json --centro 10 17 1 --metri 21 --nome vicino
python esporta.py edificio '{"piani":3,"danni":0.6}' --tema torino_1920 --nome casa   # PNG trasparente + GLB + JSON
python catalogo.py                                          # tavola degli asset
```
Servono Python 3.13, `bpy` 5.x, `numpy`, `opencv-python-headless`, `pillow`.

## Regole del kit
- `kit/` non contiene luoghi, date o fatti storici: stanno solo nelle scene.
- Gli asset usano nomi di materiale (`muro`, `scialle_a`), mai codici colore.
- 1 unità = 1 metro. Camera ortografica, azimut -45, elevazione 35. Stesso `seme` = stesso risultato.

## Limiti
- Figure con pose fisse: non sono ancora animate. Nel GLB ogni posa è un modello a sé.
- Il GLB ha colori pieni: pennellate, sporco e neve esistono solo nel PNG.
- Le ombre portate a terra non sono nello sprite: le deve aggiungere la scena o il gioco.
- Non provato in un motore di gioco né su un telefono.
- Motivi dei materiali: `nome#mattoni`, `#blocchi`, `#bugne`, `#selciato`, `#lastre`, `#nudo` (mai neve).
- `febbraio.json`: passaggio sul ghiaccio e cordone sul ponte sono da verificare sulle fonti prima dell'uso in classe.
- Carattere del catalogo: PT Serif, licenza OFL in `caratteri/`.

## Riferimenti confrontati
- Foto del corteo delle donne sulla Prospettiva Nevskij, 8 marzo 1917, dominio pubblico: https://commons.wikimedia.org/wiki/File:1917_International_Women%27s_Day_-_Petrograd.jpg (fazzoletti, cappotti, altezza e curva dello striscione, tram chiuso con cartelli sul tetto, densità della folla). La foto non è inclusa nel kit.


## Persone vere (kit/corpo.py, vestiti.py, persone.py, cast.py)

- `python persone.py` costruisce le 20 persone dell'elenco in `persone/` (circa 25 secondi l'una; `0/4`, `1/4`… per dividere il lavoro). Va lanciato una volta prima di `disegna.py`: se la cartella manca, la folla usa le vecchie figure semplici.
- Una persona nuova: in `kit/cast.py` si copia una ricetta e si cambiano corpo (sesso, età, muscoli, peso, altezza, lineamenti), posa, abiti e colori. Le pose pronte sono in `POSE`.
- `python ritratti.py [nomi]`: ritratti a olio dagli stessi modelli, in `uscita/ritratti/`.
- `python esporta_persone.py [quota]`: GLB leggeri in `uscita/asset/`. Niente scheletro: sono statue in posa.
- In una scena: `"persone": [{"ruolo": "soldato", "posa": "base", "pos": [x, y], "rz": gradi}]`, oppure i `gruppi`.
- Lo stile e i numeri da rispettare: `RIFERIMENTI.md`.

**Licenze.** Il corpo, lo scheletro, i lineamenti e gli occhi sono dati MakeHuman, pubblico dominio (CC0): `corpi/dati/LICENSE.txt`. Abiti, cappelli, barbe, pose e colori sono fatti qui. Nessun dato MetaHuman (Epic) e nessun materiale di Disco Elysium.

## Scena giocabile nel browser

La scena è un'immagine dipinta con la sua mappa di profondità. Le persone sono modelli 3D in tempo reale che ci passano davanti e dietro.

| Passo | Comando | Risultato |
|---|---|---|
| 1. Sfondo | `python sfondo.py scene/notte.json`, poi `python dipingi_sfondo.py notte` | `gioco/notte/`: due luci (fuoco spento e acceso), profondità, mappa delle altezze |
| 2. Persone | `python anima.py [nomi]` | `gioco/persone/*.glb`: 18 ossa, animazioni `fermo`, `parla`, `cammina` |
| 3. Ritratti | `python ritratti.py [nomi]` (`--prova` per un controllo veloce) | `gioco/ritratti/*.webp` |
| 4. Testi | si scrive `gioco/notte.dialoghi.json` | persone, dialoghi, promesse, finale |
| 5. Pagina | `NODI=.../node_modules node gioco/impacchetta.mjs notte uscita/la-notte-prima.html` | un solo file, si apre anche senza rete |

**Per un altro gioco sul Novecento** si cambiano la scheda in `scene/`, il file dei dialoghi e le ricette in `kit/cast.py`. Il motore `gioco/pagina/gioco.js` non contiene nomi, testi né fatti.

Nei dialoghi: `t` testo, `r` risposte, `v` nodo di arrivo, `p` promessa fatta, `sai` nota nel taccuino, `segna`/`se` cosa saputa e cosa necessaria, `esito` persona convinta, `torna` se ne può riparlare.

### Secondo motore: le marce (`"motore": "marcia"`)

Una persona guida centinaia di persone su una mappa larga. Un solo gesto: **stretti** (voce e coraggio, ma si è un bersaglio) o **larghi** (si passa ovunque, ma il coraggio cala). Prima scena: `ghiaccio`.

| Passo | Comando | Risultato |
|---|---|---|
| 1. Sfondo | `python sfondo.py scene/ghiaccio.json spento`, poi `acceso`, poi `python dipingi_sfondo.py ghiaccio` | `gioco/ghiaccio/`. Circa 11 minuti per luce |
| 2. Folla | `python folla.py [nomi]` | `gioco/folla/`: persone leggere, cavallo con cavaliere, striscioni |
| 3. Testi e regole | si scrive `gioco/ghiaccio.dialoghi.json` | dialoghi, soglie, posti, numeri, finale |
| 4. Pagina | `NODI=.../node_modules node gioco/impacchetta.mjs ghiaccio uscita/il-ghiaccio.html` | un solo file |

Il motore è `gioco/pagina/marcia.js`: non contiene nomi né fatti storici. Per le mappe grandi la scheda della scena accetta in `gioco`: `lato`, `passo`, `z`, `pianta`, `campioni`. Per provare in fretta: `?da=fiume` parte dal ghiaccio.

Gli striscioni usano Inter (OFL), compreso in Blender: PT Serif del kit non ha il cirillico.

I caratteri dei volti (tratti, emozione, rughe) sono in `CARATTERI`, dentro `kit/cast.py`.

### Da dove vengono i pezzi

- Metodo dello sfondo con profondità e pittura dei ritratti (`kit/olio.py`): progetto 3D Map Builder, stesso autore.
- Three.js, gltfpack/meshoptimizer, esbuild: licenza MIT. PT Serif e PT Sans Narrow: OFL.
- Il carattere Propaganda **non** è incluso: la sua licenza è gratuita solo per uso personale.

### Strumenti valutati

| Strumento | Esito |
|---|---|
| meshoptimizer | Usato, tramite gltfpack, per alleggerire le persone |
| Recast Navigation / navcat | Non serve: anche la folla si muove su una griglia di distanze |
| Material Maker | Utile per muri, neve e stoffe del calcolo in Blender |
| Effekseer | Possibile per fumo e spari. Ora il fuoco è scritto nella pagina |
| FastNoise Lite | Possibile per neve e terreni. Non serve ancora |
| ozz-animation | Non serve: three.js anima già le ossa |
| Jolt Physics | Non serve finché non cadono oggetti |
| Terrain3D, Voxel Tools, Wicked Engine | Legati a Godot o a un altro motore: fuori strada per un gioco nel browser |

### Che cosa non è in questo repository

- `kit/olio.py` (pittura dei ritratti): viene da un repository privato. Senza questo file `ritratti.py` non parte; i ritratti già fatti sono in `gioco/ritratti/`.
- Le immagini di `riferimenti/`: sono di altri autori, qui c'è solo il catalogo.
- I modelli `.blend` in `persone/`: si rigenerano con gli script.
