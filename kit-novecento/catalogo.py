"""Tavola degli asset: ogni riga mostra lo stesso pezzo con parametri diversi. python catalogo.py [--rifai]"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Q = Path(__file__).parent; U = Q / 'uscita' / 'asset'; C = {"piani": 3, "campate": 4, "profondita": 9, "seme": 4}
RIGHE = [
 ('edificio: un solo pezzo, quattro condizioni', 15, [('casa', 'edificio', C, {'neve': 0}, 'intatta'), ('casa_neve', 'edificio', {**C, "muro": "intonaco_b", "luci": .4, "piani": 4}, {'neve': .6}, 'un piano in più, neve, luci'), ('casa_cantiere', 'edificio', {**C, "muro": "intonaco_c", "cantiere": True}, {}, 'cantiere'), ('casa_rovina', 'edificio', {**C, "danni": .6}, {}, 'danni 0,6')]),
 ('figura: ruolo, posa, oggetto in mano', 105, [('f1', 'figura', {"ruolo": "operaia", "posa": "infreddolito"}, {}, 'operaia'), ('f2', 'figura', {"ruolo": "anziana", "posa": "grida", "capo": "scialle_b"}, {}, 'altro ruolo, posa, colore'), ('f3', 'figura', {"ruolo": "operaio", "posa": "porta", "mano": "bandiera"}, {}, 'operaio'), ('f4', 'figura', {"ruolo": "soldato", "posa": "guardia", "mano": "fucile"}, {}, 'soldato'), ('f5', 'figura', {"ruolo": "marinaio", "posa": "cammina"}, {}, 'marinaio'), ('f6', 'figura', {"ruolo": "borghese", "posa": "fermo"}, {}, 'borghese'), ('f7', 'figura', {"ruolo": "bambino", "posa": "corre"}, {}, 'bambino'), ('f8', 'cavallo', {"cavaliere": "soldato"}, {}, 'a cavallo')]),
 ('mezzi e strada', 42, [('m1', 'tram', {}, {}, 'tram'), ('m2', 'tram', {}, {'tema': 'torino_1920'}, 'tram, altro tema'), ('m3', 'carro', {"carico": "sacchi"}, {}, 'carro'), ('m4', 'carro', {"carico": "legna", "slitta": True}, {'neve': .5}, 'slitta'), ('m5', 'barricata', {"lung": 5, "alt": .7}, {}, 'barricata iniziata'), ('m6', 'barricata', {"lung": 5, "alt": 1.9}, {}, 'barricata completa')]),
 ('arredo e natura', 34, [('a1', 'lampione', {}, {}, 'lampione'), ('a2', 'colonna_manifesti', {}, {}, 'manifesti'), ('a3', 'braciere', {}, {}, 'braciere'), ('a4', 'albero', {"alt": 6}, {'neve': .5}, 'albero, inverno'), ('a5', 'albero', {"alt": 6, "foglie": .7}, {}, 'albero, estate'), ('a6', 'binari', {"lung": 9}, {}, 'binari'), ('a7', 'binari', {"lung": 12, "tolti": .5}, {}, 'binari smontati'), ('a8', 'macerie', {"larg": 4, "prof": 3, "n": 90}, {}, 'macerie')])]
F = Q / 'caratteri'; f = lambda n, s: ImageFont.truetype(str(F / n), s)
def main():
    for _, ppm, el in RIGHE:
        for nome, a, par, opz, _ in el:
            if (U / f'{nome}.json').exists() and '--rifai' not in sys.argv: continue
            r = subprocess.run([sys.executable, str(Q / 'esporta.py'), a, json.dumps(par), '--nome', nome, '--ppm', str(ppm * 1.0), '--rz', '90' if a == 'edificio' else '-35' if a in ('figura', 'cavallo') else '30', *[x for k, v in opz.items() for x in (f'--{k}', str(v))]], capture_output=True, text=True); print(r.stdout.strip().splitlines()[-1] if r.returncode == 0 else r.stderr[-900:], flush=True)
    W = 2400; T = Image.new('RGB', (W, 6000), '#ece3cf'); D = ImageDraw.Draw(T); y = 70; D.text((80, y), 'Kit Novecento: gli asset', '#1d1b17', f('PTSerif-Bold.ttf', 60)); y += 130
    for tit, _, el in RIGHE:
        D.line((80, y, W - 80, y), '#1d1b17', 3); D.text((80, y + 14), tit, '#cf2a1f', f('PTSerif-Bold.ttf', 34)); y += 80; I = [Image.open(U / f'{e[0]}.png') for e in el]; tot = sum(i.width for i in I); s = min(1, (W - 160 - 24 * len(I)) / tot); I = [i.resize((int(i.width * s), int(i.height * s)), Image.LANCZOS) for i in I]; g = (W - 160 - sum(i.width for i in I)) / len(I); h = max(i.height for i in I); x = 80
        for i, e in zip(I, el): x += g / 2; T.paste(i, (int(x), y + h - i.height), i); D.text((x + i.width / 2, y + h + 10), e[4], '#1d1b17', f('PTSerif-Regular.ttf', 25), anchor='ma'); x += i.width + g / 2
        y += h + 75
    T.crop((0, 0, W, y + 10)).save(Q / 'uscita' / 'catalogo.png')
main()
