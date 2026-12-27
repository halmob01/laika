"""Un asset alla volta, pronto per un gioco.
python esporta.py edificio '{"piani":3,"danni":0.6}' --tema torino_1920 --neve 0 --nome casa_rovinata
Scrive in uscita/asset/: NOME.png (sprite dipinto, sfondo trasparente), NOME.glb (3D leggero, colori pieni), NOME.json (parametri, misure, ancora)."""
import argparse, json
from pathlib import Path
import bpy, cv2, numpy as np
from mathutils import Vector
from kit import base, pittura, resa, scena
p = argparse.ArgumentParser(); p.add_argument('asset', choices=sorted(scena.ASSET)); p.add_argument('parametri', nargs='?', default='{}'); p.add_argument('--tema', default='pietrogrado'); p.add_argument('--neve', type=float, default=0); p.add_argument('--usura', type=float, default=.6); p.add_argument('--rz', type=float, default=0); p.add_argument('--nome'); p.add_argument('--ppm', type=float, default=32, help='pixel per metro'); A = p.parse_args()
par = json.loads(A.parametri); nome = A.nome or A.asset; U = Path(__file__).parent / 'uscita' / 'asset'; U.mkdir(parents=True, exist_ok=True)
S = dict(tema=A.tema, neve=A.neve, usura=A.usura, sole=dict(az=8, el=35, forza=4, colore='#ffe0b8'), cielo=dict(colore='#8fa6b5', forza=1.0), cose=[dict(asset=A.asset, rz=A.rz, **par)])
def limiti(f=lambda v: v): q = [f(o.matrix_world @ Vector(c)) for o in bpy.context.scene.objects if o.type == 'MESH' for c in o.bound_box]; return [min(a) for a in zip(*q)], [max(a) for a in zip(*q)]
scena.costruisci(S); bpy.context.view_layer.update(); c = scena.camera(0, 0, 0, 10); bpy.context.view_layer.update(); inv = c.matrix_world.inverted(); lo, hi = limiti(lambda v: inv @ v); w, h = hi[0] - lo[0] + 1, hi[1] - lo[1] + 1; mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2; R = c.matrix_world.to_3x3(); c.location += R @ Vector((mx, my, 0)); c.data.ortho_scale = max(w, h); W, H = int(w * A.ppm), int(h * A.ppm); resa.prepara(W, H, 48, True); f = U / f'{nome}.png'; resa.scatta(f)
i = cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; al = i[..., 3:]; fondo = cv2.inpaint((i[..., :3] * 255).astype(np.uint8), (al[..., 0] < .5).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32) / 255; liv = np.full((H, W), .25, np.float32); d = pittura.colore(pittura.dipingi(fondo, liv), vignetta=0); cv2.imwrite(str(f), (np.dstack([d, al]) * 255).astype(np.uint8))
base.imposta(semplice=True); S2 = dict(S); base.STATO['semplice'] = True; scena.costruisci(S2); lo, hi = limiti(); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.type in ('LIGHT', 'CAMERA')]; bpy.ops.export_scene.gltf(filepath=str(U / f'{nome}.glb'), export_format='GLB')
(U / f'{nome}.json').write_text(json.dumps(dict(asset=A.asset, parametri=par, tema=A.tema, neve=A.neve, usura=A.usura, rz=A.rz, pixel_per_metro=A.ppm, ancora_px=[round((-mx) * A.ppm + W / 2, 1), round(H / 2 + my * A.ppm, 1)], misure_m=[round(b - a, 2) for a, b in zip(lo, hi)]), ensure_ascii=False, indent=1)); print(nome, W, H, (U / f'{nome}.glb').stat().st_size // 1024, 'KB')
