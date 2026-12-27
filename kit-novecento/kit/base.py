"""Fondamenta del kit: colori a tema, materiali dipinti, costruttore di forme. Nessun riferimento a un gioco o a un'epoca."""
import json, math, random
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

QUI = Path(__file__).resolve().parent
TEMI = json.loads((QUI / 'temi.json').read_text())
STATO = dict(tema='pietrogrado', neve=0.0, usura=0.5, semplice=False, tracce=None)      # valori predefiniti, la scena o il singolo asset li cambiano

def imposta(**k): STATO.update({a: b for a, b in k.items() if b is not None})
def tema(nome):
    t = TEMI[nome]; return {**(tema(t['_base']) if '_base' in t else {}), **{k: v for k, v in t.items() if k[0] != '_'}}
def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def materiale(nome, neve=None, usura=None):
    """Colore del tema + pennellate + sporco in basso + neve sulle facce rivolte in alto."""
    neve = STATO['neve'] if neve is None else neve; usura = STATO['usura'] if usura is None else usura
    nudo, _, motivo = nome.partition('#'); motivo = motivo or {'mattone': 'mattoni', 'strada': 'selciato', 'marciapiede': 'lastre'}.get(nudo, '')
    if motivo == 'nudo': motivo, neve = '', 0                               # parti riparate: mai neve
    hx, tipo = tema(STATO['tema'])[nudo]; k = f"{STATO['tema']}.{nome}.{neve:.2f}.{usura:.2f}.{int(STATO['semplice'])}.{STATO['tracce']}"
    if k in bpy.data.materials: return bpy.data.materials[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; P = N['Principled BSDF']; col = lin(hx); m.diffuse_color = col
    P.inputs['Roughness'].default_value = {'metallo': .5, 'vetro': .12}.get(tipo, .88); P.inputs['Metallic'].default_value = .35 if tipo == 'metallo' else 0
    if tipo == 'luce': P.inputs['Emission Color'].default_value = col; P.inputs['Emission Strength'].default_value = .8
    P.inputs['Base Color'].default_value = col
    if STATO['semplice'] or tipo == 'luce': return m                         # per il GLB: colore pieno, senza nodi
    def n(t, **v):
        o = N.new('ShaderNode' + t)
        for a, b in v.items():
            if a[0] == '_': setattr(o, a[1:], b)
            else: o.inputs[a.replace('_', ' ')].default_value = b
        return o
    def mix(fac, a, b, modo='MIX'):
        o = N.new('ShaderNodeMix'); o.data_type = 'RGBA'; o.blend_type = modo
        for s, v in ((0, fac), (6, a), (7, b)):
            if hasattr(v, 'links'): L.new(v, o.inputs[s])
            else: o.inputs[s].default_value = v
        return o.outputs[2]
    def rampa(x, a, b):
        o = n('MapRange', From_Min=a, From_Max=b); L.new(x, o.inputs[0]); return o.outputs[0]
    geo = n('NewGeometry'); pos = geo.outputs['Position']; sep = n('SeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    def rumore(scala, stira=(1, 1, 1), dett=3, gira=(0, 0, 0)):
        mp = n('Mapping'); mp.inputs['Scale'].default_value = stira; mp.inputs['Rotation'].default_value = gira; L.new(pos, mp.inputs[0]); t = n('TexNoise', Scale=scala, Detail=dett, Roughness=.6); L.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    r, g, b, _ = col; scuro = (r * .42, g * .45, b * .56, 1); chiaro = (min(1, r * 1.45 + .02), min(1, g * 1.38 + .015), min(1, b * 1.22 + .008), 1); freddo = (r * .7 + .012, g * .86 + .03, b * 1.0 + .06, 1)
    c = mix(rampa(rumore(.55, dett=5), .4, .62), col, freddo)                                       # campiture larghe
    c = mix(rampa(rumore(3.2, (1, 1, .28), 4, (.5, .3, .4)), .54, .66), c, chiaro)                     # pennellate chiare
    c = mix(rampa(rumore(2.6, (1, 1, .35), 5, (-.4, .5, .2)), .56 - .1 * usura, .7), c, scuro)          # pennellate scure e colature
    if tipo == 'terra': c = mix(rampa(rumore(.35, dett=6), .42, .6), c, mix(.5, col, scuro))
    if tipo == 'ghiaccio':                                                # lastre e crepe
        for sc, sp in ((.13, .012), (.42, .02)):
            v = n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Scale=sc); w = n('VectorMath', _operation='ADD'); L.new(pos, w.inputs[0]); t = n('TexNoise', Scale=.4, Detail=4); L.new(pos, t.inputs['Vector']); L.new(t.outputs[1], w.inputs[1]); L.new(w.outputs[0], v.inputs['Vector']); c = mix(rampa(v.outputs[0], sp, 0), c, scuro)
    rilievo = None
    if motivo:                                                             # disegno del materiale, in metri
        if motivo == 'selciato': q = n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Scale=3.4); L.new(pos, q.inputs['Vector']); rilievo = rampa(q.outputs[0], .1, .02)
        else:
            a, b, d, mx = {'mattoni': (.27, .09, .5, .012), 'blocchi': (1.5, .62, .5, .025), 'bugne': (1.5, .42, .5, .05), 'lastre': (1.1, .75, .5, .02)}[motivo]; ps = n('SeparateXYZ'); L.new(pos, ps.inputs[0]); so = n('Math', _operation='ADD'); L.new(ps.outputs[0], so.inputs[0]); L.new(ps.outputs[1], so.inputs[1]); cb = n('CombineXYZ')
            if motivo == 'lastre': L.new(ps.outputs[1], cb.inputs[0]); L.new(ps.outputs[0], cb.inputs[1])
            else: L.new(so.outputs[0], cb.inputs[0]); L.new(ps.outputs[2], cb.inputs[1])
            q = n('TexBrick', Scale=1, Mortar_Size=mx, Brick_Width=a, Row_Height=b); q.inputs['Color1'].default_value = (.35, .35, .35, 1); q.inputs['Color2'].default_value = (.65, .65, .65, 1); L.new(cb.outputs[0], q.inputs['Vector']); rilievo = q.outputs['Fac']; gr = n('RGBToBW'); L.new(q.outputs['Color'], gr.inputs[0]); c = mix(rampa(gr.outputs[0], .35, 1.1), c, chiaro); c = mix(rampa(gr.outputs[0], .6, -.2), c, scuro)
        mu = n('Math', _operation='MULTIPLY'); L.new(rilievo, mu.inputs[0]); mu.inputs[1].default_value = .55; c = mix(mu.outputs[0], c, scuro)
    if usura > 0 and tipo == 'pennello':
        ps = n('SeparateXYZ'); L.new(pos, ps.inputs[0]); s = rampa(ps.outputs[2], 2.2, 0); mu = n('Math', _operation='MULTIPLY'); L.new(s, mu.inputs[0]); mu.inputs[1].default_value = .55 * usura; c = mix(mu.outputs[0], c, scuro)
    if neve > 0 and tipo != 'vetro':
        su = rampa(sep.outputs[2], .35, .75); st = STATO['tracce']; ru = rampa(rumore(.45 if tipo not in ('terra', 'ghiaccio') else .22 if st is None else .5, (1, 1, 1) if st is None else (1, .45, 1), 11, (0, 0, 0 if st is None else math.radians(st))), .74 - .5 * neve, (.9 if tipo not in ('terra',) else .77) - .5 * neve); mu = n('Math', _operation='MULTIPLY'); L.new(su, mu.inputs[0]); L.new(ru, mu.inputs[1]); bi = lin(tema(STATO['tema'])['neve'][0]); c = mix(mu.outputs[0], c, mix(rampa(rumore(.8, dett=6), .45, .75), bi, tuple(x * y for x, y in zip(bi, (.7, .76, .86, 1)))))
    L.new(c, P.inputs['Base Color'])
    if tipo != 'vetro':
        bu = n('Bump', Strength=.35, Distance=.05); L.new(rumore(5, (1, 1, .4), 5), bu.inputs['Height']); L.new(bu.outputs[0], P.inputs['Normal'])
    return m

class Forma:
    """Raccoglie scatole, cilindri e profili in un solo oggetto. spinta(...) entra in un sistema di riferimento locale."""
    def __init__(s, nome, seme=0, mano=0.0): s.nome, s.v, s.f, s.m, s.mats, s.pila = nome, [], [], [], [], [Matrix()]; s.rnd = random.Random(seme); s.mano = mano; s.liscie = []
    def spinta(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, sc=1): s.pila.append(s.pila[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(sc, 4)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.pila.pop()
    def _mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def grezzo(s, V, F, m, liscia=False):
        k = len(s.v); M = s.pila[-1]; j = s.mano; s.v += [tuple(M @ Vector((x + s.rnd.uniform(-j, j), y + s.rnd.uniform(-j, j), z + s.rnd.uniform(-j, j)))) for x, y, z in V]; i = s._mi(m)
        for f in F: s.f.append([k + a for a in f]); s.m.append(i); s.liscie.append(liscia)
    def scatola(s, x, y, z, a, b, h, m, rz=0, punta=1.0):
        """Centro in pianta (x, y), base a z, lati a e b, altezza h. punta < 1 stringe la cima."""
        c, q = math.cos(rz), math.sin(rz); V = []
        for zz, t in ((z, 1), (z + h, punta)): V += [(x + (u * c - w * q) * t, y + (u * q + w * c) * t, zz) for u, w in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]
        s.grezzo(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def profilo(s, anelli, m, n=10, liscia=True, tappi=True):
        """anelli: (z, raggio x, raggio y, spostamento x, spostamento y)"""
        V, F = [], []
        for z, rx, ry, dx, dy in anelli: V += [(dx + rx * math.cos(6.2832 * i / n), dy + ry * math.sin(6.2832 * i / n), z) for i in range(n)]
        for k in range(len(anelli) - 1): F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
        s.grezzo(V, F, m, liscia)
        if tappi: k = len(anelli) - 1; s.grezzo(V[:n], [tuple(range(n))[::-1]], m); s.grezzo(V[k * n:], [tuple(range(n))], m)
    def cilindro(s, x, y, z, r, h, m, r2=None, n=10, liscia=True): s.profilo([(z, r, r, x, y), (z + h, r if r2 is None else r2, r if r2 is None else r2, x, y)], m, n, liscia)
    def tubo(s, a, b, r, m, r2=None, n=6):
        a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.pila.append(s.pila[-1] @ Matrix.Translation(a) @ q); s.cilindro(0, 0, 0, r, d.length, m, r2, n); s.pila.pop()
    def corda(s, punti, raggi, m, n=8, passi=3):
        """Tubo morbido che passa per i punti; raggi: numero oppure (orizzontale, verticale). Per arti, colli, corpi."""
        P = [Vector(p) for p in punti]; Rg = [r if isinstance(r, tuple) else (r, r) for r in raggi]; Q = []; g = lambda i: min(len(P) - 1, max(0, i))
        for i in range(len(P) - 1):
            a, b, c, d = (P[g(i + j)] for j in (-1, 0, 1, 2))
            for k in range(passi + (i == len(P) - 2)): t = k / passi; e = t * t * (3 - 2 * t); Q.append((.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), tuple(x + (y - x) * e for x, y in zip(Rg[i], Rg[i + 1]))))
        V = []; Q = [(Q[0][0] - (Q[1][0] - Q[0][0]).normalized() * min(Q[0][1]) * .6, tuple(x * .55 for x in Q[0][1]))] + Q + [(Q[-1][0] + (Q[-1][0] - Q[-2][0]).normalized() * min(Q[-1][1]) * .6, tuple(x * .55 for x in Q[-1][1]))]
        for i, (p, r) in enumerate(Q):
            d = (Q[min(i + 1, len(Q) - 1)][0] - Q[max(i - 1, 0)][0]).normalized(); l = Vector((0, 1, 0)); l = (l - d * l.dot(d)); l = l.normalized() if l.length > .2 else Vector((0, 0, 1)); u = d.cross(l)
            V += [tuple(p + l * r[0] * math.cos(6.2832 * j / n) + u * r[1] * math.sin(6.2832 * j / n)) for j in range(n)]
        k = len(Q); s.grezzo(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))], m, True)
    def palla(s, x, y, z, r, m, sx=1, sy=1, sz=1, n=9, k=6, ruvida=0):
        an = []
        for i in range(k + 1): t = math.pi * i / k; e = r * math.sin(t) * (1 + s.rnd.uniform(-ruvida, ruvida)); an.append((z - r * sz * math.cos(t), max(e, .001) * sx, max(e, .001) * sy, x, y))
        s.profilo(an, m, n, True, False)
    def oggetto(s, **mk):
        me = bpy.data.meshes.new(s.nome); me.from_pydata(s.v, [], s.f); [me.materials.append(materiale(m, **mk)) for m in s.mats]; me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.liscie); me.update(); o = bpy.data.objects.new(s.nome, me); bpy.context.scene.collection.objects.link(o); return o

def scritta(testo, alt, mat, x, y, z, rz=0, padre=None):
    c = bpy.data.curves.new('scritta', 'FONT'); c.body = testo; c.size = alt * 1.35; c.extrude = .015; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new('scritta', c); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(materiale(mat, neve=0)); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'); o.parent = padre; return o
