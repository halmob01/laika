"""python ritratti.py [nomi] — ritratti a olio in gioco/ritratti/NOME.webp, dagli stessi modelli che camminano nella scena. Pittura: kit/olio.py."""
import json, math, sys, time
from pathlib import Path
import bpy, cv2, numpy as np
from mathutils import Vector
from kit import base, cast, persone, olio, vestiti as v, corpo
D = Path(__file__).parent; U = D / 'gioco/ritratti'; T = U / 'passate'; T.mkdir(parents=True, exist_ok=True)
CHI = dict(protagonista=('operaia', -30, 1, dict(fazzoletto='#d9d0ba'), (-4, 0, 0)), operaio=('operaio', 34, -1, {}, (-14, 0, 0)), anziana=('anziana', -26, 1, {}, (-34, 0, 0)), soldato=('soldato', 30, -1, {}, (-6, 0, -2)), marinaio=('marinaio', -34, 1, {}, (-4, 4, 0)), fornaia=('operaia', 28, -1, dict(giacca='#5a3a34', fazzoletto='#8d8a86', seme=21), (0, 0, 0)), borghese=('borghese', -28, 1, {}, (0, 0, 0)))
PROVA = '--prova' in sys.argv                          # solo il render, per guardare i volti in fretta
for n in [x for x in sys.argv[1:] if x[0] != '-'] or CHI:
    t0 = time.time(); r, az, lato, k, te = CHI[n]; bpy.ops.wm.read_factory_settings(use_empty=True); base.imposta(tema='pietrogrado', neve=0); o = cast.crea(r, {'testa': te} | ({f'{a}.{l}': d for l, q in (('L', 1), ('R', -1)) for a, d in (('braccio', (.05, .3 * q, -1)), ('avambraccio', (.2, .15 * q, -1)), ('mano', (.2, .1 * q, -1)))} if r in ('operaio', 'operaia') else {}), **k); s = persone.ULTIMA[0]; c = s.c; SC = bpy.context.scene
    m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = 1; me = o.data; a = np.empty(len(me.vertices), np.float32); me.attributes['pezzo'].data.foreach_get('value', a); a = np.round(a).astype(int); rg = np.random.default_rng(3); G = {}; I = np.ones((len(a), 4), np.float32)
    for q in np.unique(a): nome = {0: 'skin', 1: 'hair'}.get(q // 100, s.nomi_pezzi[q % 100] + str(q % 100)); G.setdefault(nome, [round(float(x), 3) for x in rg.uniform(.05, .95, 3)]); I[a == q, :3] = G[nome]
    y = me.color_attributes.new('idc', 'FLOAT_COLOR', 'POINT'); y.data.foreach_set('color', I.ravel()); V = v.punti(o)
    for w in me.materials:
        for g in w.node_tree.nodes:
            if g.type == 'MAP_RANGE': g.inputs[3].default_value = g.inputs[4].default_value = 1.35
    gl = lambda p, b='head': c.G[b][0] @ np.asarray(p, float) + c.G[b][1]; occhi = (gl(c.g('eye.L')) + gl(c.g('eye.R'))) / 2; naso = gl(s.punti['naso']); ctr = Vector(occhi + [0, 0, -.075]); W, H, sp = 760, 1000, .60
    di = lambda A, E: Vector((math.cos(math.radians(A)) * math.cos(math.radians(E)), math.sin(math.radians(A)) * math.cos(math.radians(E)), math.sin(math.radians(E))))
    def sole(A, E, f, col, mor): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); SC.collection.objects.link(l); l.data.energy = f; l.data.angle = mor; l.data.color = col; l.rotation_euler = di(A, E).to_track_quat('Z', 'Y').to_euler()
    sole(az + 54 * lato, 30, 5.2, (1, .93, .82), .10); sole(az - 115 * lato, 12, 2.2, (1, .55, .32), .2); w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.32, .55, .62, 1); bg.inputs[1].default_value = .42
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.type = 'ORTHO'; cam.location = ctr + di(az, 1) * 20; cam.rotation_euler = di(az, 1).to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = sp * H / W; P = H / cam.data.ortho_scale; up = cam.rotation_euler.to_matrix(); px = lambda p: [W / 2 + (Vector(p) - ctr).dot(up.col[0]) * P, H / 2 - (Vector(p) - ctr).dot(up.col[1]) * P]
    f = c.G['head'][0] @ [1, 0, 0]; lf = c.G['head'][0] @ [0, 1, 0]; red = [(px(naso), .024, .95)] + [(px(naso - f * .03 + lf * q * .04 + [0, 0, .006]), .03, .6) for q in (1, -1)] + [(px(occhi - f * .07 + lf * q * .078), .03, .7) for q in (1, -1)] + [(px(naso - f * .018 + [0, 0, -.04]), .022, .45)]; B = str(T / n); json.dump(dict(head=px(occhi + f * .02), foot=[0, 0], P=P, nose=px(naso), red=red), open(B + '.json', 'w')); json.dump(G, open(B + '_g.json', 'w'))
    R = SC.render; y = SC.cycles; R.engine = 'CYCLES'; y.device = 'CPU'; R.resolution_x, R.resolution_y = W, H; R.film_transparent = True; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'; vs = SC.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = .55; y.samples = 6 if PROVA else 20; y.use_denoising = True; y.max_bounces = 3; L = SC.view_layers[0]
    def scatta(x): R.filepath = B + x + '.png'; bpy.ops.render.render(write_still=True)
    def mat(tipo):
        m = bpy.data.materials.new(tipo); m.use_nodes = True; q = m.node_tree
        if tipo == 'creta': b = q.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.6, .6, .6, 1); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; return m
        q.nodes.clear(); e = q.nodes.new('ShaderNodeEmission'); u = q.nodes.new('ShaderNodeOutputMaterial'); q.links.new(e.outputs[0], u.inputs[0])
        if tipo == 'n': g = q.nodes.new('ShaderNodeNewGeometry'); z = q.nodes.new('ShaderNodeVectorMath'); z.operation = 'MULTIPLY_ADD'; z.inputs[1].default_value = z.inputs[2].default_value = (.5,) * 3; q.links.new(g.outputs['Normal'], z.inputs[0]); q.links.new(z.outputs[0], e.inputs[0])
        else: g = q.nodes.new('ShaderNodeVertexColor'); g.layer_name = 'idc' if tipo == 'i' else 'colore'; q.links.new(g.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.25 if tipo == 'a' else 1
        return m
    scatta('')
    if PROVA: continue
    L.material_override = mat('creta'); y.samples = 14; scatta('_c'); y.samples = 1; y.use_denoising = False; y.pixel_filter_type = 'BOX'; y.filter_width = .01; vs.look = 'None'; vs.exposure = 0; vs.view_transform = 'Raw'; L.material_override = mat('i'); scatta('_i'); L.material_override = mat('n'); scatta('_n'); vs.view_transform = 'Standard'; y.samples = 4; L.material_override = mat('a'); scatta('_a')
    F, J, kk = olio.oil(B, n, 'bust'); g = olio.ground(H, W, n, list(olio.WHO).index(n), F[..., 3], kk, 'bust'); A = F[..., 3:]; cv2.imwrite(str(U / f'{n}.webp'), (np.clip(g * (1 - A) + F[..., :3] * A, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print('RITRATTO', n, round(time.time() - t0), 's', flush=True)
