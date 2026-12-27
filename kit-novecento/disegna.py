"""python disegna.py scene/NOME.json [--largo 2400] [--campioni 64]  ->  uscita/NOME-render.png, NOME-maschera.png, NOME.png"""
import argparse, time
from pathlib import Path
from kit import pittura, resa, scena
p = argparse.ArgumentParser(); p.add_argument('scena'); p.add_argument('--largo', type=int, default=2400); p.add_argument('--campioni', type=int, default=64); p.add_argument('--solo-render', action='store_true'); p.add_argument('--centro', type=float, nargs=3); p.add_argument('--metri', type=float, help='larghezza inquadrata'); p.add_argument('--nome'); A = p.parse_args()
S = scena.leggi(A.scena); n = A.nome or Path(A.scena).stem; U = Path(__file__).parent / 'uscita'; t = time.time(); scena.costruisci(S); c = S['camera']; c.update({k: v for k, v in (('centro', A.centro), ('largo', A.metri)) if v}); scena.camera(*c['centro'], c['largo'], c.get('az', -45), c.get('el', 35)); h = int(A.largo * c.get('rapporto', 9 / 16)); resa.prepara(A.largo, h, A.campioni); resa.scatta(U / f'{n}-render.png'); print('render', int(time.time() - t), flush=True)
if not A.solo_render: resa.maschera(U / f'{n}-maschera.png'); pittura.esegui(U / f'{n}-render.png', U / f'{n}-maschera.png', U / f'{n}.png', **S.get('pittura', {})); print('dipinto', int(time.time() - t))
