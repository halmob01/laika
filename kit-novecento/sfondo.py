"""python sfondo.py scene/NOME.json [passata] [px_metro] — la scena come sfondo di gioco, in gioco/NOME/.
Passate: spento (senza fuochi e lampade), acceso (tutto), profondita (16 bit), quote (pianta delle altezze, per camminare). Senza passata: tutte.
Metodo del progetto Rozzano isometrica (3D Map Builder): immagine calcolata + profondità, persone in tempo reale."""
import json, math, sys, time
from pathlib import Path
import bpy, cv2, numpy as np
from kit import pittura, resa, scena
S = scena.leggi(sys.argv[1]); n = Path(sys.argv[1]).stem; U = Path(__file__).parent / 'gioco' / n; U.mkdir(parents=True, exist_ok=True); PASS = [sys.argv[2]] if len(sys.argv) > 2 else ['spento', 'acceso', 'profondita', 'quote']; c = S['camera']; G = S['gioco']; px = float(sys.argv[3]) if len(sys.argv) > 3 else G['px_metro']
W, H = round(c['largo'] * px), round(c['largo'] * c['rapporto'] * px); az, el, dist = c.get('az', -45), c.get('el', 35), 260; F = 40 if c['largo'] <= 40 else 100
def misura(f, w, h):
    """Distanza dalla camera, in metri."""
    s = bpy.context.scene; m = bpy.data.materials.new('z'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeCameraData'); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs['View Z Depth'], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); s.view_layers[0].material_override = m; y = s.cycles; y.samples = 1; y.use_adaptive_sampling = False; y.use_denoising = False; y.pixel_filter_type = 'BOX'; y.filter_width = .01; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0; s.render.resolution_x, s.render.resolution_y = w, h; r = s.render.image_settings; r.file_format = 'OPEN_EXR'; r.color_mode = 'RGB'; r.color_depth = '32'; s.render.filepath = str(f); bpy.ops.render.render(write_still=True); i = bpy.data.images.load(str(f)); q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); f.unlink(); q = q.reshape(h, w, 4)[::-1, :, 0]; return np.where(q <= 0, 1e4, q)
def due(q, lo, hi): k = np.clip((q - lo) / (hi - lo) * 65535, 0, 65535).astype(np.uint16); return np.dstack([k * 0, k & 255, k >> 8]).astype(np.uint8)     # BGR: alto nel rosso, basso nel verde
for p in PASS:
    t = time.time(); Q = dict(S)
    if p in ('spento', 'quote', 'profondita'): Q['lampade'] = [] if p == 'spento' else S.get('lampade', [])
    if p == 'acceso' and 'notte' in S: Q |= {k: S['notte'][k] for k in ('sole', 'cielo')}; Q['cose'] = [{**o, 'luci': S['notte']['luci']} if o['asset'] == 'edificio' else o for o in S['cose']]
    if p == 'quote': Q['cose'] = [o for o in S['cose'] if o['asset'] not in ('cavi', 'fumo', 'albero', 'lampione', 'striscione')]        # sospesi: non fermano chi cammina sotto
    scena.costruisci(Q); fiamme = [o for o in bpy.data.objects if o.get('asset') == 'braciere']
    for o in fiamme:                                                       # il fuoco vero lo disegna la pagina
        me = o.data; via = [i for i, m in enumerate(me.materials) if m and ('fuoco' in m.name or 'fiamma' in m.name or 'luce' in m.name)]; import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in via], context='FACES'); b.to_mesh(me); b.free()
    scena.camera(*c['centro'], c['largo'], az, el, dist)
    if p in ('spento', 'acceso'): resa.prepara(W, H, G.get('campioni', 40)); resa.scatta(U / f'{p}-r.png'); I = cv2.imread(str(U / f'{p}-r.png')).astype(np.float32) / 255; cv2.imwrite(str(U / f'{p}-r.npy.png'), (I * 255).astype(np.uint8)); (U / f'{p}-r.npy.png').unlink()
    if p == 'profondita': resa.prepara(W, H, 1); q = misura(U / 'z.exr', W // 2, H // 2); cv2.imwrite(str(U / 'z.webp'), due(q, dist - F, dist + F), [cv2.IMWRITE_WEBP_QUALITY, 101])
    if p == 'quote':
        (LX, LY), k, (z0, z1) = G.get('lato', [24, 24]), 1 / G.get('passo', .1), G.get('z', [-2, 8]); nx, ny = round(LX * k), round(LY * k); o = bpy.data.objects.new('alto', bpy.data.cameras.new('alto')); bpy.context.scene.collection.objects.link(o); o.data.type = 'ORTHO'; o.data.ortho_scale = max(LX, LY); o.data.clip_end = 200; cx, cy = G.get('pianta', c['centro'][:2]); o.location = (cx, cy, 100); bpy.context.scene.camera = o; resa.prepara(nx, ny, 1); q = 100 - misura(U / 'q.exr', nx, ny); q = q[::-1]                       # riga 0 = y minore
        cv2.imwrite(str(U / 'quote.png'), due(np.clip(q, z0, z1), z0, z1)); quote = dict(x0=cx - LX / 2, y0=cy - LY / 2, passo=1 / k, n=nx, z=[z0, z1]) | (dict(ny=ny) if ny != nx else {}); (U / 'scena.json').write_text(json.dumps(dict(nome=S['titolo'], camera=dict(az=az, el=el, dist=dist, c=c['centro'], largo=c['largo'], alto=c['largo'] * c['rapporto'], z=[dist - F, dist + F]), quote=quote, sole=S['sole'], fuoco=G['fuoco']) | {k: v for k, v in dict(notte=S.get('notte'), fuochi=G.get('fuochi')).items() if v}))
    print('SFONDO', p, W, H, round(time.time() - t), 's', flush=True)
