"""Corpo umano vero (base MakeHuman, CC0): forma per età, costituzione e lineamenti; scheletro; posa. Coordinate: +x avanti, +y sinistra, z su, metri."""
import gzip, json, math, struct
from functools import lru_cache
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent.parent / 'corpi' / 'dati'

@lru_cache(None)
def pacco(f):
    b = gzip.open(D / f).read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o0 = (8 + n + 3) // 4 * 4; T = {'Uint32Array': '<u4', 'Uint8Array': 'u1', 'Float32Array': '<f4', 'Uint16Array': '<u2'}
    tot = max(a['offset'] + a['length'] * np.dtype(T[a['type']]).itemsize for a in h['arrays']); o0 = o0 if o0 + tot <= len(b) else 8 + n
    return h['meta'], {a['name']: np.frombuffer(b, T[a['type']], a['length'], o0 + a['offset']) for a in h['arrays']}
@lru_cache(None)
def indice(): return json.loads((D / 'web/index.json').read_text())['targets']
@lru_cache(None)
def bersaglio(n):
    m, a = pacco('web/targets/' + indice()[n]); s, c, sc = m['targets'][n]
    q = lambda k: (np.cumsum(a[k + 'lo'][s:s + c].astype(np.int64) | a[k + 'hi'][s:s + c].astype(np.int64) << 8) & 65535).astype(np.uint16).astype(np.int16).astype(np.float32) * sc
    return np.cumsum(a['idx'][s:s + c].astype(int)), np.stack([q('x'), q('y'), q('z')], 1)
K = lambda v: np.stack([v[:, 2], v[:, 0], v[:, 1]], 1) / 10                         # assi e unità del kit
def rot(asse, g):
    a = np.array(asse, float); a /= np.linalg.norm(a); t = math.radians(g); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * k + (1 - math.cos(t)) * k @ k

class Corpo:
    def __init__(s, sesso='female', eta=.5, muscoli=.5, peso=.5, altezza=1.65, tratti=None, espressione=None):
        """eta: 0 giovane, 1 vecchio. muscoli e peso: 0-1. tratti: {'nose/nose-hump': .6, ...}; negativo = verso opposto (decr, down, in)."""
        m, a = pacco('base.pack'); s.v = a['positions'].reshape(-1, 3).astype(np.float32).copy(); s.a = a; s.bones = {b['name']: b for b in m['bones']}; s.jj = m['joints']; s.nomi = [b['name'] for b in m['bones']]
        tri = lambda x: {'min': max(0, 1 - 2 * x), 'average': 1 - abs(2 * x - 1), 'max': max(0, 2 * x - 1)}
        for e, we in (('young', 1 - eta), ('old', eta)):
            s.applica(f'macrodetails/caucasian-{sesso}-{e}', we)
            for mu, wm in tri(muscoli).items():
                for pe, wp in tri(peso).items(): s.applica(f'macrodetails/universal-{sesso}-{e}-{mu}muscle-{pe}weight', we * wm * wp)
        opp = (('incr', 'decr'), ('up', 'down'), ('out', 'in'), ('forward', 'backward'), ('convex', 'concave'))
        for n, w in (tratti or {}).items():
            for nn in ([n.replace('*', 'l'), n.replace('*', 'r')] if '*' in n else [n]):
                fatto = nn in indice() and not s.applica(nn, w)
                if not fatto:
                    c = [(f'{nn}-{p}', f'{nn}-{q}') for p, q in opp if f'{nn}-{p}' in indice()]; assert c, nn; s.applica(c[0][0 if w > 0 else 1], abs(w))
        for n, w in (espressione or {}).items(): s.applica(n, w)
        s.v = K(s.v); s.pelle = 13380; h = s.v[:s.pelle, 2]; s.v[:, 2] -= h.min(); s.scala = altezza / np.ptp(h); s.v *= s.scala; s.riposo = s.v.copy(); s.G = {b: (np.eye(3), np.zeros(3)) for b in s.nomi}
        s.facce = a['faceVerts'].reshape(-1, 4).astype(int); s.fuv = a['faceUVs'].reshape(-1, 4).astype(int); s.uv = a['uvs'].reshape(-1, 2)
        W = np.zeros((len(s.v), len(s.nomi)), np.float32); r = np.repeat(np.arange(len(s.v)), np.diff(a['wOff'].astype(int))); W[r, a['wBone']] = a['wVal']; s.W = W / np.maximum(W.sum(1, keepdims=True), 1e-6)
    def applica(s, n, w):
        if w > 1e-4: i, d = bersaglio(n); s.v[i] += d * w
    def g(s, osso, capo='head'): return s.riposo[s.jj[f'{osso}____{capo}']].mean(0)
    def posa(s, P):
        """P: {'upperarm01.L': [(asse, gradi), ...]}. Assi del corpo: x avanti, y sinistra, z su."""
        R = {n: np.eye(3) for n in s.nomi}
        for n, el in P.items():
            for asse, gr in el: R[n] = rot({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(asse, asse), gr) @ R[n]
        G = {}
        def su(n):
            if n in G: return G[n]
            b = s.bones[n]; p = b.get('parent'); A, t = su(p) if p else (np.eye(3), np.zeros(3)); h = s.g(n); G[n] = (A @ R[n], A @ (h - R[n] @ h) + t); return G[n]
        [su(n) for n in s.nomi]; s.G = G; s.v = s.pelle_su(s.riposo, s.W); return s
    def pelle_su(s, V, W):
        A = np.stack([s.G[n][0] for n in s.nomi]); T = np.stack([s.G[n][1] for n in s.nomi]); return np.einsum('vb,bij,vj->vi', W, A, V, optimize=True).astype(np.float32) + W @ T.astype(np.float32)
    def testa(s): return s.G['head']
    def pezzo(s, f):
        """Accessorio agganciato al corpo (scarpe, occhi, capelli, sopracciglia): segue forma e posa."""
        m, a = pacco('proxies/' + f + '.pack'); r = a['refs'].reshape(-1, 3).astype(int); w = a['weights'].reshape(-1, 3); of = a['offsets'].reshape(-1, 3); sc = m.get('scale'); Vm = np.stack([s.riposo[:, 1], s.riposo[:, 2], s.riposo[:, 0]], 1) * 10
        e = np.array([abs(Vm[int(p), k] - Vm[int(q), k]) / d for k, (p, q, d) in enumerate(sc)]) if sc else np.full(3, s.scala)
        V = K((Vm[r] * w[..., None]).sum(1) + of * e); W = (s.W[r] * np.clip(w, 0, None)[..., None]).sum(1); W /= np.maximum(W.sum(1, keepdims=True), 1e-6); fs = a['faceSizes']; fv, fu = a['faceVerts'].astype(int), a['faceUVs'].astype(int); k = 4 if len(fv) == 4 * len(fs) else None
        if k: F, U = fv.reshape(-1, 4), fu.reshape(-1, 4)
        else: ta = np.cumsum(fs)[:-1]; F, U = np.split(fv, ta), np.split(fu, ta)
        return s.pelle_su(V.astype(np.float32), W), F, U, a['uvs'].reshape(-1, 2), m.get('material') or {}, a['deleteVerts'].astype(int)
    def pulite(s, F, U):
        """Toglie il quarto vertice ripetuto dei triangoli."""
        return [(tuple(dict.fromkeys(map(int, f))), tuple(int(u[list(f).index(x)]) for x in dict.fromkeys(f))) for f, u in zip(F, U)]

OSSA = {'braccio': 'upperarm01', 'avambraccio': 'lowerarm01', 'mano': 'wrist', 'coscia': 'upperleg01', 'gamba': 'lowerleg01', 'piede': 'foot'}
FINE = {'braccio': 'lowerarm01', 'avambraccio': 'wrist', 'mano': 'finger3-1', 'coscia': 'lowerleg01', 'gamba': 'foot', 'piede': 'toe1-1'}
def allinea(a, b):
    a, b = a / np.linalg.norm(a), np.array(b, float) / np.linalg.norm(b); k = np.cross(a, b); s = np.linalg.norm(k); return np.eye(3) if s < 1e-6 else rot(k, math.degrees(math.atan2(s, a @ b)))
def atteggia(c, P):
    """Posa descritta a parole semplici. Direzioni nel mondo: {'braccio.L': (x, y, z)}; rotazioni in gradi: {'schiena': (piega, lato, gira), 'collo':…, 'testa':…, 'bacino':…}; 'pugno.L': 0-1."""
    R = {}
    for n, ossa in (('bacino', ['root']), ('schiena', ['spine04', 'spine03', 'spine02', 'spine01']), ('collo', ['neck01', 'neck02']), ('testa', ['head'])):
        if n in P:
            p, l, g = P[n]; k = len(ossa)
            for o in ossa: R[o] = rot(Z3, g / k) @ rot(Y3, p / k) @ rot(X3, l / k)
    for l in 'LR':
        if f'spalla.{l}' in P: R[f'clavicle.{l}'] = rot(X3, P[f'spalla.{l}'] * (1 if l == 'L' else -1))
    def globale(n):
        M = np.eye(3); cat = []
        while n: cat.append(n); n = c.bones[n].get('parent')
        for q in cat[::-1]: M = M @ R.get(q, np.eye(3))
        return M
    for k in OSSA:                                                          # dall'alto verso il basso: ogni osso guarda dove gli si dice
        for l in 'LR':
            d = P.get(f'{k}.{l}')
            if d is None: continue
            o = f'{OSSA[k]}.{l}'; r = c.g(f'{FINE[k]}.{l}') - c.g(o); R[o] = np.eye(3); R[o] = allinea(r, globale(o).T @ np.array(d, float))
    for l in 'LR':
        w = P.get(f'pugno.{l}', .3); tr = c.g(f'finger5-1.{l}') - c.g(f'finger2-1.{l}'); pol = c.g(f'finger1-3.{l}', 'tail')
        d = c.g(f'finger3-1.{l}', 'tail') - c.g(f'finger3-1.{l}'); s = 1 if (rot(tr, 40) @ d) @ (pol - c.g(f'finger3-1.{l}')) > (rot(tr, -40) @ d) @ (pol - c.g(f'finger3-1.{l}')) else -1
        for f in range(2, 6):
            for j, g in ((1, 75), (2, 85), (3, 55)): R[f'finger{f}-{j}.{l}'] = rot(tr, s * g * w * (1 + .06 * (f - 3)))
        for j, g in ((2, 28), (3, 40)): R[f'finger1-{j}.{l}'] = rot(tr, s * g * w)
    G = {}
    def su(n):
        if n not in G: p = c.bones[n].get('parent'); A, t = su(p) if p else (np.eye(3), np.zeros(3)); h = c.g(n); r = R.get(n, np.eye(3)); G[n] = (A @ r, A @ (h - r @ h) + t)
        return G[n]
    [su(n) for n in c.nomi]; c.G = G; c.v = c.pelle_su(c.riposo, c.W); dz = c.v[:c.pelle, 2].min(); c.G = {n: (A, t - [0, 0, dz]) for n, (A, t) in G.items()}; c.v = c.pelle_su(c.riposo, c.W); return c
X3, Y3, Z3 = np.eye(3)
