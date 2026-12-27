"""Persone che si muovono: scheletro leggero (18 ossa), pesi, animazioni e GLB standard (three.js, Godot, Unity, Unreal).
La persona si costruisce in una posa qualunque; le animazioni sono scritte con le stesse parole di atteggia() (direzioni nel mondo)."""
import json, math, struct
import bpy, numpy as np
from scipy.spatial import cKDTree
from . import vestiti as v, persone
from .corpo import atteggia, rot, X3, Y3, Z3
OSSA = [('bacino', None, 'root'), ('schiena', 'bacino', 'spine03'), ('petto', 'schiena', 'spine01'), ('collo', 'petto', 'neck01'), ('testa', 'collo', 'head')] + [q for l in 'LR' for q in ((f'braccio.{l}', 'petto', f'upperarm01.{l}'), (f'avambraccio.{l}', f'braccio.{l}', f'lowerarm01.{l}'), (f'mano.{l}', f'avambraccio.{l}', f'wrist.{l}'), (f'coscia.{l}', 'bacino', f'upperleg01.{l}'), (f'gamba.{l}', f'coscia.{l}', f'lowerleg01.{l}'), (f'piede.{l}', f'gamba.{l}', f'foot.{l}'))]
NOMI = [o[0] for o in OSSA]; PADRE = [NOMI.index(o[1]) if o[1] else -1 for o in OSSA]; MH = {o[2]: i for i, o in enumerate(OSSA)}
NEUTRA = {'schiena': (3, 0, 0), 'collo': (2, 0, 0), 'testa': (-4, 0, 0)} | {k: v_ for l, q in (('L', 1), ('R', -1)) for k, v_ in {f'braccio.{l}': (.02, .36 * q, -1), f'avambraccio.{l}': (.16, .20 * q, -1), f'mano.{l}': (.2, .1 * q, -1), f'pugno.{l}': .45, f'coscia.{l}': (.02, .09 * q, -1), f'gamba.{l}': (-.04, .04 * q, -1), f'piede.{l}': (1, .18 * q, -.45)}.items()}

def cammina(t, stile):
    """t: 0-1, un ciclo (due passi). stile: ampiezza, molle, busto, braccia."""
    P = {}; a, m = stile.get('passo', .44), stile.get('molle', 1); s = math.sin(2 * math.pi * t); P['schiena'] = (stile.get('busto', 6), 1.5 * s, 7 * s); P['bacino'] = (0, 0, -5 * s); P['collo'] = (0, 0, -3 * s); P['testa'] = (-stile.get('busto', 6) * .8, 0, -3 * s)
    for l, q, f in (('L', 1, 0), ('R', -1, .5)):
        u = (t + f) % 1; an = a * math.cos(2 * math.pi * u); d = -math.sin(2 * math.pi * u)          # u = 0: tallone avanti; 0-.5 appoggio; .5-1 volo
        volo = max(0, math.sin(2 * math.pi * (u - .5))) if u > .5 else 0; app = max(0, math.sin(2 * math.pi * u)) if u < .5 else 0; gin = .10 + .92 * m * volo ** 1.1 * (1 if u < .82 else 1 - (u - .82) / .18 * .55) + .16 * app * (u < .25) + (.45 * (u - .36) / .14 if .36 < u <= .5 else .45 * max(0, 1 - (u - .5) / .12) if u > .5 else 0)
        th = an + .05; sh = th - gin; P[f'coscia.{l}'] = (math.sin(th), .055 * q, -math.cos(th)); P[f'gamba.{l}'] = (math.sin(sh), .02 * q, -math.cos(sh))
        pi = -.42 + .26 * max(0, math.cos(2 * math.pi * u)) * (u < .15 or u > .8) - (1.0 * np.clip((u - .33) / .17, 0, 1) if u <= .5 else 1.0 * np.clip(1 - (u - .5) / .22, 0, 1)); P[f'piede.{l}'] = (math.cos(pi), .13 * q, math.sin(pi))
        br = -stile.get('braccia', .42) * math.cos(2 * math.pi * u); P[f'braccio.{l}'] = (math.sin(br), stile.get('largo', .27) * q, -math.cos(br)); fo = br + .30 + .25 * max(0, br); P[f'avambraccio.{l}'] = (math.sin(fo), .10 * q, -math.cos(fo)); P[f'mano.{l}'] = (math.sin(fo + .1), .06 * q, -math.cos(fo + .1)); P[f'pugno.{l}'] = .45
    return P
def mescola(P, D):
    """Aggiunge a una posa piccole rotazioni (schiena, collo, testa, bacino)."""
    Q = dict(P)
    for k, d in D.items(): Q[k] = tuple(np.array(Q.get(k, (0, 0, 0)), float) + d)
    return Q
def fermo(P, t, r):
    s = lambda f, a=0: math.sin(2 * math.pi * (f * t) + a + r); D = {'schiena': (.9 * s(3), .7 * s(1), 1.0 * s(1, 1)), 'collo': (-.5 * s(3, .4), 0, 0), 'testa': (1.2 * s(1, 2), .8 * s(2, 1), 5 * s(1, .5) + 2 * s(2, 2))}; return mescola(P, D)
def parla(P, t, r):
    s = lambda f, a=0: math.sin(2 * math.pi * (f * t) + a + r); Q = mescola(P, {'schiena': (2 + 1.6 * s(2), 1.0 * s(1), 2 * s(1, 1)), 'testa': (3.2 * s(4) - 1, 1.6 * s(3, 1), 5 * s(2, .5))}); d = np.array(P.get('avambraccio.R', (.2, 0, -1)), float); d = d / np.linalg.norm(d)
    al = .5 + .5 * s(2, 1.2); Q['avambraccio.R'] = tuple(d + np.array([.16, -.06, .32]) * al * .7); Q['mano.R'] = tuple(np.array(P.get('mano.R', d), float) / max(1e-6, np.linalg.norm(P.get('mano.R', d))) + np.array([.1, -.1, .45]) * al * .7); return Q

def quat(R):
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-3: q = np.array([(R[2, 1] - R[1, 2]), (R[0, 2] - R[2, 0]), (R[1, 0] - R[0, 1])]) / (4 * w); return np.array([*q, w])
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(1 + R[i, i] - R[j, j] - R[k, k]) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; q[3] = (R[k, j] - R[j, k]) / s; return q
def stato(c): return np.stack([c.G[m][0] for m in MH]), np.stack([c.G[m][0] @ c.g(m) + c.G[m][1] for m in MH])
def pesi(s, V, pezzo, F, mani_ferme=False):
    """Pesi delle 18 ossa: presi dal corpo più vicino; cappelli rigidi alla testa; gonne divise con dolcezza tra le due gambe."""
    c = s.c; gr = np.zeros((len(c.nomi), len(NOMI)), np.float32)
    for i, n in enumerate(c.nomi):
        while n not in MH: n = c.bones[n].get('parent') or 'root'
        gr[i, MH[n]] = 1
    WB = c.W[:c.pelle] @ gr; d, i = cKDTree(c.v[:c.pelle]).query(V, 6); k = 1 / (d + .008); W = (WB[i] * k[..., None]).sum(1) / k.sum(1)[:, None]; cl = (pezzo // 100).astype(int); nomi = {j % 100: o for j, o in enumerate(s.nomi_pezzi)}; nn = np.array([nomi.get(int(p % 100), '') for p in pezzo])
    st = np.isin(nn, ['gonna', 'cappotto', 'scialle']); hip = c.G['upperleg01.L'][0] @ c.g('upperleg01.L') + c.G['upperleg01.L'][1]; hz, kz = hip[2], (c.G['lowerleg01.L'][0] @ c.g('lowerleg01.L') + c.G['lowerleg01.L'][1])[2]; I = NOMI.index
    br = W[:, [I(f'{a}.{l}') for a in ('braccio', 'avambraccio', 'mano') for l in 'LR']].sum(1); g = st & (V[:, 2] < hz + .06) & (br < .5)
    if g.any():
        p = V[g]; giu = np.clip((hz + .06 - p[:, 2]) / .22, 0, 1) * .86; la = .5 + .5 * np.clip(p[:, 1] / .13, -1, 1); la = la * la * (3 - 2 * la); st2 = np.clip((kz + .08 - p[:, 2]) / .35, 0, 1) * .55; Q = np.zeros((len(p), len(NOMI))); Q[:, 0] = 1 - giu
        for l, a in (('L', la), ('R', 1 - la)): Q[:, I(f'coscia.{l}')] = giu * a * (1 - st2); Q[:, I(f'gamba.{l}')] = giu * a * st2
        W[g] = Q
    W = np.where(st[:, None], v.liscia(W, F, 3), W); te = np.isin(cl, [1, 2]) | (nn == 'occhi'); W[te] = 0; W[te, I('testa')] = 1
    if mani_ferme: ta = np.isin(nn, ['asta', 'p']) & (V[:, 2] < (c.G['neck01'][0] @ c.g('neck01') + c.G['neck01'][1])[2] - .06) | (nn == 'asta') & (abs(V[:, 0]) + abs(V[:, 1]) > .5); W[ta] = 0; W[ta, I('petto')] = 1            # ciò che si tiene in mano segue il petto
    j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); w /= w.sum(1, keepdims=True); return j, w
GL = lambda a: np.asarray(a)[..., [1, 2, 0]]                              # assi glTF: y in alto, z avanti
def glb(f, V, N, C, F, J, W, posti, anim, extra):
    B = bytearray(); viste, acc = [], []
    def metti(a, tipo, comp, norm=False, target=None, mm=False):
        while len(B) % 4: B.append(0)
        viste.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes} | ({'target': target} if target else {})); B.extend(a.tobytes()); q = {'bufferView': len(viste) - 1, 'componentType': comp, 'count': len(a), 'type': tipo} | ({'normalized': True} if norm else {})
        if mm: b = a.reshape(len(a), -1); q |= {'min': b.min(0).tolist(), 'max': b.max(0).tolist()}
        acc.append(q); return len(acc) - 1
    f4 = lambda a: np.ascontiguousarray(a, np.float32); n4 = np.zeros((len(N), 4), np.int8); n4[:, :3] = np.round(GL(N) * 127); w8 = np.round(W * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); c4 = np.full((len(C), 4), 65535, np.uint16); c4[:, :3] = np.round(np.clip(C, 0, 1) * 65535)
    at = {'POSITION': metti(f4(GL(V)), 'VEC3', 5126, target=34962, mm=True), 'COLOR_0': metti(c4, 'VEC4', 5123, True, 34962), 'JOINTS_0': metti(J.astype(np.uint8), 'VEC4', 5121, target=34962), 'WEIGHTS_0': metti(w8.astype(np.uint8), 'VEC4', 5121, True, 34962)}
    at['NORMAL'] = metti(f4(GL(N)), 'VEC3', 5126, target=34962); ix = metti(F.astype(np.uint16 if len(V) < 65536 else np.uint32).ravel(), 'SCALAR', 5123 if len(V) < 65536 else 5125, target=34963)
    ib = np.tile(np.eye(4, dtype=np.float32), (len(NOMI), 1, 1)); ib[:, 3, :3] = -GL(posti); bi = metti(ib.reshape(-1, 16), 'MAT4', 5126)
    nodi = [{'name': n, 'translation': GL(posti[i] - (posti[PADRE[i]] if PADRE[i] >= 0 else 0)).tolist()} | ({'children': k} if (k := [j for j, p in enumerate(PADRE) if p == i]) else {}) for i, n in enumerate(NOMI)]; nodi.append({'name': extra['nome'], 'mesh': 0, 'skin': 0}); nodi.append({'name': 'radice', 'children': [0, len(NOMI)]}); an = []
    for nome, (dur, Q, T) in anim.items():
        ti = metti(f4(np.linspace(0, dur, len(Q))), 'SCALAR', 5126, mm=True); sa, ch = [], []
        for i in range(len(NOMI)): sa.append({'input': ti, 'output': metti(f4(Q[:, i]), 'VEC4', 5126), 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sa) - 1, 'target': {'node': i, 'path': 'rotation'}})
        sa.append({'input': ti, 'output': metti(f4(T), 'VEC3', 5126), 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sa) - 1, 'target': {'node': 0, 'path': 'translation'}}); an.append({'name': nome, 'samplers': sa, 'channels': ch})
    js = {'asset': {'version': '2.0', 'generator': 'kit-novecento', 'extras': extra}, 'scene': 0, 'scenes': [{'nodes': [len(nodi) - 1]}], 'nodes': nodi, 'meshes': [{'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'materials': [{'name': 'dipinto', 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': .85}}], 'skins': [{'joints': list(range(len(NOMI))), 'inverseBindMatrices': bi, 'skeleton': 0}], 'animations': an, 'accessors': acc, 'bufferViews': viste}
    while len(B) % 4: B.append(0)
    js['buffers'] = [{'byteLength': len(B)}]; j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x4E4942) + B)
def anima(s, f, durata, n, mani_ferme=False):
    """f(t) -> posa. Restituisce rotazioni locali (assi glTF) e posizione del bacino, rispetto alla posa di costruzione."""
    R0, _ = stato(s.c); Q, T, P = [], [], []
    for i in range(n + 1):
        atteggia(s.c, f(i / n % 1)); R, p = stato(s.c); D = np.einsum('nij,nkj->nik', R, R0); L = [D[k] if PADRE[k] < 0 else D[PADRE[k]].T @ D[k] for k in range(len(NOMI))]; q = np.stack([quat(x) for x in L]); q[:, :3] = GL(q[:, :3])
        if mani_ferme: q[[k for k, x in enumerate(NOMI) if x[:3] in ('bra', 'ava', 'man')]] = [0, 0, 0, 1]
        if Q: q *= np.where((q * Q[-1]).sum(1) < 0, -1, 1)[:, None]
        Q.append(q); T.append(GL(p[0])); P.append(p)
    atteggia(s.c, s.posa); return (durata, np.stack(Q), np.stack(T)), np.stack(P)
def esporta(o, file, quota=.14, stile=None, giocabile=False, seme=1, mani_ferme=False):
    """o: persona appena costruita con cast.crea(). giocabile: aggiunge la camminata."""
    s = persone.ULTIMA[0]; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = quota; m.use_collapse_triangulate = True; v.cotto(o); me = o.data; V, N = v.punti(o), persone.normali(o); F = np.array([p.vertices[:] for p in me.polygons]); a = np.empty(len(V), np.float32); me.attributes['pezzo'].data.foreach_get('value', a); a = np.round(a); C = np.empty(len(V) * 4, np.float32); me.color_attributes['colore'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]
    J, W = pesi(s, V, a, F, mani_ferme); _, posti = stato(s.c); r = np.random.default_rng(seme).uniform(0, 6.28); an = {'fermo': anima(s, lambda t: fermo(s.posa, t, r), 9, 54, mani_ferme)[0], 'parla': anima(s, lambda t: parla(s.posa, t, r), 5, 60, mani_ferme)[0]}; ex = {'nome': o.name, 'licenza': 'corpo MakeHuman CC0; abiti e colori del kit', 'altezza': round(float(np.ptp(V[:, 2])), 3)}
    if giocabile:
        st = dict(stile or {}); d = st.get('durata', 1.05); an['cammina'], P = anima(s, lambda t: cammina(t, st), d, 32); k = NOMI.index('piede.L'); x = P[:, k, 0]; ex['velocita'] = round(float((x[2] - x[13]) / (11 / 32 * d)), 3)
    glb(file, V, N, C, F, J, W, posti, an, ex); return ex, len(F)
