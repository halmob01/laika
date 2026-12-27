"""python anima.py [nomi] — persone con scheletro e animazioni, in gioco/persone/NOME.glb. L'elenco è qui sotto."""
import sys, time
from pathlib import Path
import bpy
from kit import base, cast, animate
D = Path(__file__).parent / 'gioco/persone'; D.mkdir(parents=True, exist_ok=True)
CHI = {   # nome: (ricetta, posa, varianti, cammina?)
    'protagonista': ('operaia', animate.NEUTRA, dict(fazzoletto='#d9d0ba'), dict(durata=1.0, passo=.34, busto=5, braccia=.38, largo=.30)), 'passante': ('operaio', animate.NEUTRA, dict(giacca='#3c4450', seme=11), dict(durata=1.16, passo=.36, busto=10, molle=.9)),
    'soldato': ('soldato', None, {}, None), 'anziana': ('anziana', None, {}, None), 'operaio': ('operaio', 'infreddolito', {}, None), 'marinaio': ('marinaio', None, {}, None), 'fornaia': ('operaia', 'infreddolito', dict(giacca='#5a3a34', fazzoletto='#8d8a86', seme=21), None)}
for n in sys.argv[1:] or CHI:
    t = time.time(); r, posa, k, st = CHI[n]; bpy.ops.wm.read_factory_settings(use_empty=True); base.imposta(tema='pietrogrado', neve=0); o = cast.crea(r, posa, **k); o.name = n; ex, tri = animate.esporta(o, D / f'{n}.glb', stile=st, giocabile=st is not None, seme=len(n), mani_ferme=st is None and n != 'marinaio'); print('GLB', n, tri, (D / f'{n}.glb').stat().st_size // 1024, 'KB', ex, round(time.time() - t), 's', flush=True)
