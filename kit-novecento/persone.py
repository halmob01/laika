"""python persone.py [parte/parti] — costruisce le persone dell'ELENCO in persone/*.blend (circa 25 s l'una). Esempio con quattro processi: 0/4 1/4 2/4 3/4."""
import sys, time
from pathlib import Path
import bpy
from kit import base, cast
a, n = map(int, (sys.argv[1] if len(sys.argv) > 1 else '0/1').split('/')); solo = sys.argv[2:]; D = Path(__file__).parent / 'persone'; D.mkdir(exist_ok=True)
for i, (nome, posa, k) in enumerate([e for e in cast.ELENCO if not solo or f'{e[0]}_{e[1]}' in solo]):
    if i % n != a: continue
    t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); base.imposta(tema='pietrogrado', neve=0); o = cast.crea(nome, posa, **k); o.name = o.data.name = f'{nome}_{posa}'; bpy.data.libraries.write(str(D / f'{o.name}.blend'), {o}, compress=True); print(o.name, round(time.time() - t), 's', flush=True)
