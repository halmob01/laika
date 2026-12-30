"""python folla.py [nomi] — la folla: persone leggere (circa 1400 triangoli) che camminano, il cavallo con cavaliere, gli striscioni.
In gioco/folla/. Sono fatte per essere ripetute a centinaia; per chi parla da vicino resta anima.py."""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from PIL import Image, ImageDraw, ImageFont
from kit import animate, base, cast, oggetti
D = Path(__file__).parent / 'gioco/folla'; D.mkdir(parents=True, exist_ok=True); TRI = 1400
DONNA, UOMO, VECCHIA = dict(durata=1.0, passo=.34, busto=5, braccia=.38, largo=.30), dict(durata=1.16, passo=.36, busto=10, molle=.9), dict(durata=1.2, passo=.26, busto=14, braccia=.2, largo=.3)
CHI = {'donna1': ('operaia', dict(giacca='#33464c', fazzoletto='#d9d0ba'), DONNA), 'donna2': ('operaia', dict(giacca='#5a3a34', fazzoletto='#b9b2a2', seme=21), DONNA), 'donna3': ('operaia', dict(giacca='#565040', fazzoletto='#8397a0', seme=33), DONNA), 'vecchia': ('anziana', {}, VECCHIA),
       'uomo1': ('operaio', dict(giacca='#3c4450', seme=11), UOMO), 'uomo2': ('operaio', dict(giacca='#6a4a30', seme=5), UOMO), 'soldato': ('soldato', {}, None)}
def persona(n):
    r, k, st = CHI[n]; bpy.ops.wm.read_factory_settings(use_empty=True); base.imposta(tema='pietrogrado', neve=0); o = cast.crea(r, animate.NEUTRA if st else None, **k); o.name = n
    return animate.esporta(o, D / f'{n}.glb', quota=TRI / sum(len(p.vertices) - 2 for p in o.data.polygons), stile=st, giocabile=st is not None, seme=len(n), mani_ferme=st is None)[1]
def cavallo():
    """Sedici momenti del passo, con la stessa maglia: posizioni in millimetri (int16), poi colori (uint8) per vertice."""
    bpy.ops.wm.read_factory_settings(use_empty=True); base.imposta(tema='pietrogrado', neve=0, usura=0); T = base.tema('pietrogrado'); Q = []
    for i in range(16):
        o = oggetti.cavallo(passo=.02 + .36 * math.sin(2 * math.pi * i / 16), cavaliere='soldato'); me = o.data; me.calc_loop_triangles(); F = np.array([t.vertices[:] for t in me.loop_triangles]); V = np.array([v.co[:] for v in me.vertices]); Q.append(V[F].reshape(-1, 3)); M = [me.materials[t.material_index].name.split('.')[1].split('#')[0] for t in me.loop_triangles]; bpy.data.objects.remove(o)
    C = np.array([base.lin(T[m][0])[:3] for m in M]).repeat(3, 0); (D / 'cavallo.bin').write_bytes(np.round(np.stack(Q) * 1000).astype('<i2').tobytes() + np.round(np.clip(C, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).tobytes()); (D / 'cavallo.json').write_text(json.dumps(dict(vertici=len(C), momenti=16))); return len(F)
def striscioni():
    f = ImageFont.truetype(open(Path(bpy.utils.system_resource('DATAFILES', path='fonts')) / 'Inter.woff2', 'rb'), 150); f.set_variation_by_axes([32, 900]); # Inter, OFL, compreso in Blender: ha il cirillico e la Ѣ di prima del 1918
    r = np.random.default_rng(3)
    for n, t in dict(pane='ХЛѢБА!', guerra='ДОЛОЙ ВОЙНУ!', zar='ДОЛОЙ ЦАРЯ!').items():
        i = Image.new('RGB', (1280, 256), '#c8201a'); d = ImageDraw.Draw(i); x = 640 - d.textlength(t, f, features=None) / 2
        for c in t: d.text((x, 20 + r.integers(-7, 8)), c, '#e2d7ba', f); x += d.textlength(c, f)
        a = np.asarray(i).astype(float) * (1 + .10 * np.sin(np.arange(1280) / 41)[None, :, None]) + r.normal(0, 5, (256, 1280, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((640, 128)).save(D / f'striscione-{n}.webp', quality=88)
for n in sys.argv[1:] or [*CHI, 'cavallo', 'striscioni']: t = time.time(); q = {'cavallo': cavallo, 'striscioni': striscioni}.get(n, lambda: persona(n))(); print('FOLLA', n, q, round(time.time() - t), 's', flush=True)
