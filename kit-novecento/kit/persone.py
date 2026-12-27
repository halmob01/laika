"""Persone vere: corpo CC0, abiti cuciti e lasciati cadere, colore dipinto sui vertici (viaggia anche nel GLB).
Regole dello stile in RIFERIMENTI.md: piani grandi, un colore forte a testa, bordi chiari, naso e orecchie rossi."""
import math
import bpy, numpy as np
from mathutils import Vector
from . import vestiti as v
from .corpo import Corpo, atteggia, rot
from .base import lin
H = lambda h: np.array(lin(h)[:3])
ULTIMA = [None]                                                         # l'ultima persona costruita: serve a kit/animate.py
CLASSI = ['pelle', 'peli', 'testa', 'stoffa', 'cosa']                   # che cos'è ogni pezzo (attributo 'pezzo' = indice * 100 + numero)
def classe(n):
    n = n.split('.')[0]; return 0 if n == 'volto' or n == 'occhi' else 1 if n in ('capelli', 'barba', 'baffi') else 2 if n in ('papacha', 'berretto', 'marinaio', 'bombetta', 'fazzoletto', 'visiera') else 3 if n in ('cappotto', 'gonna', 'calzoni', 'scialle', 'collo', 'stivali', 'punta', 'cintura') else 4

def vicini(F, n):
    E = np.array([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]); E = np.unique(np.sort(E, 1), axis=0); return np.concatenate([E, E[:, ::-1]]), None
def media(A, E, n, k=1):
    g = np.maximum(np.bincount(E[:, 0], minlength=n), 1)
    for _ in range(k): S = np.zeros_like(A); np.add.at(S, E[:, 0], A[E[:, 1]]); A = .4 * A + .6 * S / (g[:, None] if A.ndim > 1 else g)
    return A
def normali(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def macchie(V, passo, r, stira=(1, 1, .45), n=1):
    """Tocchi di pennello: ogni zona ha un tono suo, con bordi irregolari."""
    q = V * np.array(stira); lo, hi = q.min(0) - passo, q.max(0) + passo; m = max(8, int(np.prod((hi - lo) / passo) * .8)); S = r.uniform(lo, hi, (min(m, 6000), 3)); t = r.normal(0, 1, len(S)); w = q + r.normal(0, passo * .10, q.shape); from scipy.spatial import cKDTree; return np.clip(t[cKDTree(S).query(w)[1]], -1.6, 1.6)
def dipingi(o, base, r, linee=None, scuri=None, basso=.45, bordo=.55, tocco=.12, pelle=None, lucido=False):
    """Colore sui vertici. linee: 0-1 per vertice, tratti chiari (orli, baveri). scuri: 0-1, tratti scuri (chiusure, pieghe). pelle: colore già pronto per vertice."""
    V, N = v.punti(o), normali(o); n = len(V); E, _ = vicini(v.facce(o), n); C = np.tile(H(base), (n, 1)) if pelle is None else pelle.copy()
    d = V[E[:, 1]] - V[E[:, 0]]; cu = np.zeros(n); np.add.at(cu, E[:, 0], (d * N[E[:, 0]]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-5)); cu /= np.maximum(np.bincount(E[:, 0], minlength=n), 1); cu = media(cu, E, n, 2); s = np.percentile(abs(cu), 92) + 1e-6; cav = np.clip(cu / s, 0, 1); spi = np.clip(-cu / s, 0, 1)
    caldo, freddo = np.array([1.12, 1.0, .82]), np.array([.80, .95, 1.16]); C = C * .80 + C.mean(1, keepdims=True) * .20; L = np.clip(N @ np.array([.45, -.35, .82]), -1, 1); f = np.clip(L * .9 + .1, -1, 1)[:, None]
    C = C * .80 * np.where(f > 0, 1 + .40 * f, 1 + .28 * f) * np.where(f > 0, 1 + (caldo - 1) * f, 1 + (freddo - 1) * -f)          # luce dipinta: caldo sopra, freddo sotto
    C *= (1 + tocco * macchie(V, .075, r))[:, None] * (1 + tocco * .8 * macchie(V, .022, r, (1, 1, .3)))[:, None]; C = C * (1 - .10 * (macchie(V, .10, r) > .7)[:, None] * np.array([1.3, 1, .4]))
    z = np.clip((V[:, 2] - V[:, 2].min()) / max(np.ptp(V[:, 2]), .01), 0, 1); C *= (1 - basso * (1 - z) ** 1.5)[:, None]                                       # verso il basso si spegne
    C = C * (1 - .62 * cav[:, None] ** .8); C = C + (C * 1.1 + .035) * (bordo * spi[:, None] ** 2)
    if scuri is not None: C = C * (1 - .78 * np.clip(scuri, 0, 1)[:, None])
    if linee is not None: a = np.clip(linee, 0, 1)[:, None]; C = C * (1 - a) + (C * .5 + np.array([.50, .46, .38]) * .75) * a
    colora(o, C, lucido); return o
def colora(o, C, lucido=False):
    a = o.data.color_attributes.get('colore') or o.data.color_attributes.new('colore', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(np.float32).ravel()); o.data.color_attributes.active_color = a
    k = 'dipinto.lucido' if lucido else 'dipinto'; m = bpy.data.materials.get(k)
    if not m: m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; q = t.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'colore'; p = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeObjectInfo'); g = t.nodes.new('ShaderNodeMapRange'); g.inputs[3].default_value, g.inputs[4].default_value = 1.05, 1.6; h = t.nodes.new('ShaderNodeHueSaturation'); t.links.new(i.outputs['Random'], g.inputs[0]); t.links.new(g.outputs[0], h.inputs['Value']); t.links.new(q.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .38 if lucido else .85; p.inputs['Specular IOR Level'].default_value = .5 if lucido else .2
    o.data.materials.clear(); o.data.materials.append(m)

def infittisci(o, R):
    a = o.data.attributes.new('rip', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(R, np.float32).ravel()); m = o.modifiers.new('su', 'SUBSURF'); m.levels = m.render_levels = 1; v.cotto(o); q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.attributes['rip'].data.foreach_get('vector', q); o.data.attributes.remove(o.data.attributes['rip']); return q.reshape(-1, 3)
def orlo(o, k=2):
    """1 sui bordi aperti del capo, sfumato in k passi."""
    F = v.facce(o); from collections import Counter; c = Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f))); a = np.zeros(len(o.data.vertices)); [a.__setitem__(list(e), 1) for e, q in c.items() if q == 1]; E, _ = vicini(F, len(a)); b = a.copy()
    for i in range(k): m = np.zeros_like(b); np.maximum.at(m, E[:, 0], b[E[:, 1]]); b = np.maximum(b, m * (1 - (i + 1) / (k + 1)))
    return b
def appoggia(c, o, V=None):
    """Porta nella posa un pezzo costruito a riposo, copiando i pesi del corpo."""
    V = v.punti(o) if V is None else V; W = v.liscia(v.pesi(c, V), v.facce(o), 2); v.metti(o, c.pelle_su(V.astype(np.float32), W)); return o
def rigido(c, o, osso='head'): A, t = c.G[osso]; v.metti(o, v.punti(o) @ A.T.astype(np.float32) + t.astype(np.float32)); return o
def riga(P, a, b): d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)

class Persona:
    def __init__(s, nome, corpo, posa, seme=1, testa=1.05, mani=1.12):
        s.nome = nome; s.r = np.random.default_rng(seme); s.c = c = Corpo(**corpo); s.pezzi = []; s.urti = []
        for b, k in [('head', testa)] + [(f'wrist.{l}', mani) for l in 'LR']:                 # testa e mani un poco più grandi: si leggono da lontano
            fi = {b}
            while True:
                n = {x for x in c.nomi if c.bones[x].get('parent') in fi} | fi
                if n == fi: break
                fi = n
            w = c.W[:, [c.nomi.index(x) for x in fi]].sum(1)[:, None]; g = c.g(b); c.riposo = c.riposo + (c.riposo - g) * (k - 1) * w
        s.posa = dict(posa); atteggia(c, posa); s.vita, s.collo = c.g('spine04')[2], c.g('neck01')[2]; B0 = c.riposo[:c.pelle]; s.fianco = abs(B0[(abs(B0[:, 2] - s.vita) < .02) & (abs(B0[:, 1]) < .24)][:, 1]).max(); s.F = [tuple(f) for f in c.facce if max(f) < c.pelle]; s.corpo = v.oggetto('corpo', c.v[:c.pelle], s.F); v.ostacolo(s.corpo)
    def gruppo(s, *pre): return s.c.W[:s.c.pelle][:, [i for i, n in enumerate(s.c.nomi) if n.startswith(pre)]].sum(1)
    TESTA = ('head', 'jaw', 'special', 'temporalis', 'levator', 'oris', 'orbicularis', 'risorius', 'tongue', 'eye', 'neck', 'oculi', 'nasalis', 'frontalis', 'platysma')
    # ---- abiti
    def calzoni(s, col, agio=.020, fine=.36, campana=0, piega=1.6):
        c = s.c; p = [v.busto(c, s.vita + .03, c.g('upperleg01.L')[2] - .06, lambda z: agio)]
        for l in 'LR': p.append(s.gamba(l, lambda t: agio + campana * max(0, t - .5) * .12 + .004, fine))
        o = v.cuci('calzoni', p, .017); v.taglia(o, lambda C, N: (C[:, 2] < fine + .012) | (C[:, 2] > s.vita + .015) & (N[:, 2] > .5)); V = v.punti(o); appoggia(c, o); v.cade(o, np.maximum(np.clip((V[:, 2] - s.vita + .10) / .05, 0, 1), np.clip((fine + .05 - V[:, 2]) / .03, 0, 1) * (campana == 0)), 14, piega=piega); v.ostacolo(o); s.pezzi.append(o); return dipingi(o, col, s.r)
    def gamba(s, l, agio, giu):
        c = s.c; a, b, w = c.g(f'upperleg01.{l}'), c.g(f'lowerleg01.{l}'), c.g(f'foot.{l}'); W = c.W[:c.pelle]; P = c.riposo[:c.pelle][W[:, [i for i, n in enumerate(c.nomi) if n.endswith(l) and 'leg' in n]].sum(1) > .5]; an = []; zs = np.arange(a[2] - .02, giu - 1e-6, -.03)
        for i, z in enumerate(zs):
            t = (a[2] - z) / (a[2] - b[2]); p = a + (b - a) * t if t < 1 else b + (w - b) * (b[2] - z) / (b[2] - w[2]); p = np.array([p[0], p[1], z]); Q = P[abs(P[:, 2] - z) < .02]; an.append(v.anello(Q if len(Q) > 4 else p[None], p, v.X, v.Y, agio(i / len(zs))))
        V, F = v.tubo(an); return V, [f[::-1] for f in F]
    def stivali(s, col='#1d1a1a', alti=.42, agio=.009):
        c = s.c; W = c.W[:c.pelle]; pz = []
        for l in 'LR':
            P = c.riposo[:c.pelle]; Q = P[W[:, [i for i, n in enumerate(c.nomi) if n.endswith(l) and n.startswith(('foot', 'toe', 'lowerleg'))]].sum(1) > .5]; f = c.g(f'foot.{l}'); basso = Q[Q[:, 2] < .10]; an = []; xs = np.linspace(basso[:, 0].min() - .004, basso[:, 0].max() + .012, 12); m = c.g(f'toe1-1.{l}') - f
            for i, x in enumerate(xs): K = basso[abs(basso[:, 0] - x) < .022]; p = np.array([x, K[:, 1].mean(), K[:, 2].mean()]); a = v.anello(K, p, v.Y, v.Z, agio); a[:, 2] = np.maximum(a[:, 2], -.008); k = .55 if i in (0, 11) else 1; an.append(p + (a - p) * k)
            pz.append(v.tubo(an))
            an = [v.anello(Q[(abs(Q[:, 2] - z) < .02) & (Q[:, 0] < f[0] + .08)], np.array([*Q[(abs(Q[:, 2] - z) < .02) & (Q[:, 0] < f[0] + .08)][:, :2].mean(0), z]), v.X, v.Y, agio + .010 * np.clip((z - .12) / .1, 0, 1) + .006 * (z > alti - .05)) for z in np.arange(.03, alti, .03)]; pz.append(v.tubo(an))
        o = v.cuci('stivali', pz, .011); V = v.punti(o); appoggia(c, o); s.pezzi.append(o); s.urti.append(o); return dipingi(o, col, s.r, lucido=True, basso=.1, bordo=1.3, scuri=np.clip(1 - abs(V[:, 2] - .012) / .008, 0, 1) * .8)
    def gonna(s, col, ampia=.15, fine=.09, linea=None):
        c = s.c; o = v.cuci('gonna', [v.busto(c, s.vita + .04, fine, lambda z: .014 + max(0, s.vita - z) ** 1.1 * ampia)], .019); v.taglia(o, lambda C, N: (C[:, 2] < fine + .014) | (C[:, 2] > s.vita + .02) & (N[:, 2] > .6)); V = v.punti(o); W = v.liscia(v.pesi(c, V, s.vita), v.facce(o)); v.metti(o, c.pelle_su(V, W)); v.cade(o, np.clip((V[:, 2] - s.vita + .06) / .05, 0, 1), 26, piega=2.5); v.ostacolo(o); s.pezzi.append(o); return dipingi(o, col, s.r, linee=np.clip(1 - abs(V[:, 2] - fine - .07) / .012, 0, 1) * (linea or 0))
    def cappotto(s, col, fine=.55, agio=.028, ampia=.12, manica=.028, bavero=True, chiuso=.9, bottoni='#c9b98c', doppio=False, orli=.55, stretta=None, lucido=False, piega=2.5, collo=.05, fodera=None):
        """fine: quota dell'orlo. stretta: colore della cintura. doppio: doppiopetto."""
        c = s.c; o = v.cuci('cappotto', [v.busto(c, s.collo + .02, fine, lambda z: agio + max(0, s.vita - z) * ampia - (.012 if stretta and abs(z - s.vita) < .04 else 0))] + [v.manica(c, l, lambda t: manica + .006 - .016 * t ** 2, .025) for l in 'LR'], .0155); wl, bl = c.g('wrist.L'), c.g('lowerarm01.L'); d = (wl - bl) / np.linalg.norm(wl - bl); m = np.array([1, -1, 1]); lat = lambda P: ((P - wl) @ d, (P - wl * m) @ (d * m))
        def via(C, N): a, b = lat(C); return (C[:, 2] < fine + .012) | (C[:, 2] > s.collo + .008) & (abs(C[:, 1]) < .12) | (a > .014) & (C[:, 1] > .2) | (b > .014) & (C[:, 1] < -.2)
        v.taglia(o, via); V = v.punti(o); k = (orlo(o, 0) > 0) & (V[:, 2] < fine + .05); V[k, 2] = fine + .012; v.metti(o, V); W = v.liscia(v.pesi(c, V, s.vita), v.facce(o)); a, b = lat(V); br = np.maximum(np.where(V[:, 1] > .2, a, -9), np.where(V[:, 1] < -.2, b, -9)); fr = V[:, 0] > c.g('spine03')[0] + .03; R = V.copy()
        v.metti(o, c.pelle_su(V, W)); tiene = np.clip((V[:, 2] - s.collo + .07) / .05, 0, 1) * (abs(V[:, 1]) < .17); tiene = np.maximum(tiene, np.clip((br + .035) / .02, 0, 1) * .9)
        if stretta: tiene = np.maximum(tiene, np.clip(1 - abs(V[:, 2] - s.vita) / .025, 0, 1))
        v.cade(o, tiene, 24, piega=piega); V = R = infittisci(o, R); a, b = lat(V); br = np.maximum(np.where(V[:, 1] > .2, a, -9), np.where(V[:, 1] < -.2, b, -9)); fr = V[:, 0] > c.g('spine03')[0] + .03; y0 = .055 if doppio else .008; ch = np.clip(1 - abs(V[:, 1] - y0) / .006, 0, 1) * fr; li = orlo(o, 1) * orli; al = s.collo - .005; pe = c.g('spine02')[2] - .02
        li = np.maximum(li, np.clip(1 - abs(V[:, 1] - y0 + .016) / .0055, 0, 1) * fr * orli * .8); li = np.maximum(li, np.clip(1 - abs(br + .055) / .006, 0, 1) * orli * .7)
        if bavero:                                                         # bavero dipinto: triangolo più scuro con filo chiaro
            for q in (1, -1):
                A, B = np.array([.0, q * .085, al]), np.array([.0, y0 * .5 + q * .006, pe - .06]); C2 = np.array([0, q * .115, pe + .075]); pl = V * [0, 1, 1]; li = np.maximum(li, np.clip(1 - np.minimum(riga(pl, A, C2), riga(pl, C2, B)) / .006, 0, 1) * fr * orli)
        ch = np.maximum(ch, np.clip(1 - abs(abs(V[:, 1]) - .115) / .008, 0, 1) * (abs(V[:, 2] - s.vita + .09) < .008 * 1.8) * 0)
        o.modifiers.clear(); dipingi(o, col, s.r, linee=li, scuri=ch * chiuso, lucido=lucido); s.pezzi.append(o); v.ostacolo(o); s.sopra = o; s.rip = R; s.davanti = fr
        if bottoni:
            P = v.punti(o); Nn = normali(o)
            for z in np.arange(pe - .05, max(fine + .12, s.vita - .22), -.095):
                for y in ((-.045, .062) if doppio else (y0 - .02,)):
                    k = np.argmin(np.where(fr, np.linalg.norm((R - [0, y, z]) * [0, 1, 1], axis=1), 9)); s.palla(P[k] + Nn[k] * .004, .0095, bottoni)
        if stretta: s.cintura(stretta)
        if collo: s.colletto(col, collo, orli)
        return o
    def cintura(s, col, alta=.022, fibbia='#b9a468'):
        R, P = s.rip, v.punti(s.sopra); k = (abs(R[:, 2] - s.vita) < .022) & (abs(R[:, 1]) < s.fianco + .05); A = P[k]; c0 = A.mean(0); n = s.c.G['spine04'][0] @ v.Z; u = np.cross(v.Y, n); u /= np.linalg.norm(u); w = np.cross(n, u); a = v.anello(A, c0, u, w, .002); V = np.concatenate([a - n * alta, a + n * alta]); N = v.N; o = v.oggetto('cintura', V, [(j, (j + 1) % N, N + (j + 1) % N, N + j) for j in range(N)]); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; v.cotto(o); s.pezzi.append(o); dipingi(o, col, s.r, basso=0, lucido=True); f = max(a, key=lambda p: p @ u); s.scatola(f + u * .004, (u, w, n), (.004, .022, .026), fibbia)
    def colletto(s, col, alto=.05, orli=.5, pelo=None, largo=.010, risvolto=True):
        c = s.c; z0 = s.collo - .012; P = c.riposo[:c.pelle]; ok = (abs(P[:, 2] - z0 - .02) < .03) & (np.linalg.norm(P[:, :2] - c.g('neck01')[:2], axis=1) < .13); an = []; 
        for t in np.linspace(0, 1, 5): p = np.array([*c.g('neck01')[:2], z0 + alto * t]); a = v.anello(P[ok], p, v.X, v.Y, largo + .006 * t); da = np.clip((a[:, 0] - p[0]) / .07, 0, 1); a[:, 2] -= .022 * da ** 2 * (1 + t * .4); an.append(a)
        if risvolto: an += [an[-1] + (an[-1] - np.array([*c.g('neck01')[:2], z0 + alto])) * .09 * np.array([1, 1, 0]) - [0, 0, alto * .5]]
        N = v.N; V = np.concatenate(an); F = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(an) - 1) for j in range(N) if j not in (0, N - 1)]
        o = v.oggetto('collo', V, F); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .02 if pelo else .006; v.cotto(o); m = o.modifiers.new('u', 'SUBSURF'); m.levels = m.render_levels = 1; v.cotto(o); A, t = c.G['neck01']; B, u = c.G['spine01']; Q = v.punti(o); k = np.clip((Q[:, 2] - z0) / alto, 0, 1)[:, None] * .5; v.metti(o, (Q @ A.T + t) * k + (Q @ B.T + u) * (1 - k)); s.pezzi.append(o); zz = Q[:, 2]; dipingi(o, pelo or col, s.r, basso=0, tocco=.3 if pelo else .1, linee=None if pelo else np.clip((zz - z0 - alto + .012) / .008, 0, 1) * orli * .7); return o
    # ---- pezzi piccoli
    def palla(s, p, r, col): 
        import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=r); me = bpy.data.meshes.new('b'); b.to_mesh(me); o = bpy.data.objects.new('bottone', me); bpy.context.scene.collection.objects.link(o); v.metti(o, v.punti(o) + np.array(p)); s.pezzi.append(o); colora(o, np.tile(H(col), (len(me.vertices), 1)), True); return o
    def scatola(s, p, assi, mezze, col, lucido=True):
        V = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float) * mezze @ np.stack(assi) + p; o = v.oggetto('p', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], False); s.pezzi.append(o); C = np.tile(H(col), (8, 1)) * np.linspace(.7, 1.25, 8)[:, None]; colora(o, C, lucido); return o
    def asta(s, a, b, r0, r1, col, n=10, lucido=False, piatta=1):
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([p + r * (np.cos(t)[:, None] * u * piatta + np.sin(t)[:, None] * w) for p, r in ((a, r0), (b, r1))]); o = v.oggetto('asta', V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]); s.pezzi.append(o); colora(o, np.tile(H(col), (2 * n, 1)) * np.concatenate([1 + .3 * np.sin(t), .8 + .3 * np.sin(t)])[:, None], lucido); return o
    def palmo(s, l): return s.c.G[f'wrist.{l}'][0] @ ((s.c.g(f'finger3-1.{l}') + s.c.g(f'finger3-2.{l}')) / 2 * .6 + s.c.g(f'finger1-3.{l}') * .4) + s.c.G[f'wrist.{l}'][1]
    # ---- testa
    def volto(s, pelle='#b08a78', capelli='#3a2a20', rosso=.6, barba=0, baffi=0, coperti=False, rasatura=.35, attaccatura=.55, folti=.010, labbra='#8a4a44', guanti=None, lunghi=0):
        """Volto dipinto. rosso: naso, guance, orecchie. barba e baffi: 0-1. attaccatura: quota della fronte dove iniziano i capelli (0 occhi, 1 cima)."""
        c = s.c; tw = s.gruppo(*s.TESTA); ma = s.gruppo('wrist', 'finger', 'metacarpal'); P0 = c.riposo[:c.pelle]; F = [f for f in s.F if all(tw[i] > .4 or ma[i] > .45 for i in f)]; us = np.array(sorted({i for f in F for i in f})); ix = {k: i for i, k in enumerate(us)}; Ff = [[ix[i] for i in f] for f in F]; o = v.oggetto('volto', c.v[us], Ff); a = o.data.attributes.new('w', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.stack([tw[us], ma[us], 0 * us], 1).astype(np.float32).ravel()); P = infittisci(o, P0[us]); q = np.empty(len(P) * 3, np.float32); o.data.attributes['w'].data.foreach_get('vector', q); tw, ma = q.reshape(-1, 3)[:, :2].T; s.fF = v.facce(o); s.pezzi.append(o); s.volto_o = o
        C = np.tile(H(pelle), (len(P), 1)); te = tw > .5; hz = c.g('eye.L')[2]; top = P[te][:, 2].max(); bz = c.g('jaw', 'tail')[2]; R = H('#a8342a'); m = lambda p, r: np.exp(-(np.linalg.norm(P - p, axis=1) / r) ** 2)[:, None]
        naso = P[np.argmax(np.where(te & (abs(P[:, 2] - (hz * .55 + bz * .45)) < .05), P[:, 0], -9))]; boc = (c.g('oris05') if 'oris05' in c.bones else naso - [.02, 0, .035]); boc = np.array([naso[0] - .02, 0, naso[2] - .034]); mento = P[np.argmin(np.where(te & (P[:, 0] > naso[0] - .05), P[:, 2], 9))]
        def metti(C, col, a): return C * (1 - a) + col * a
        C *= 1 - .10 * np.clip((hz - P[:, 2]) / .1, 0, 1)[:, None]                                         # sotto più spento
        C = metti(C, H('#6d6a72'), rasatura * np.clip((boc[2] + .022 - P[:, 2]) / .02, 0, 1)[:, None] * (P[:, 0] > naso[0] - .10)[:, None])  # barba rasata: grigio-blu
        for y in (1, -1): e = c.g('eye.L') * [1, y, 1]; C = metti(C, C * np.array([.45, .40, .46]), .8 * m(e + [.01, 0, .004], .021)); C = metti(C, C * np.array([.75, .5, .55]), .5 * m(e + [.012, 0, -.02], .013)); C = metti(C, R, rosso * .55 * m(np.array([naso[0] - .035, y * .038, naso[2] + .004]), .022)); k = P[np.argmax(np.where(te & (abs(P[:, 2] - hz) < .05), P[:, 1] * y, -9))]; C = metti(C, R, rosso * .8 * m(k, .032)); sp = np.array([naso[0] - .026, y * .031, hz + .0195]); q = (P - sp) * [.35, .8, 3.6] + (P[:, 1:2] * y - .034) * [0, 0, 1.0]; C = metti(C, H(capelli) * .8, .75 * np.exp(-(np.linalg.norm(q, axis=1) / .0165) ** 4)[:, None])
        C = metti(C, R, rosso * m(naso, .019)); C = metti(C, np.array([.62, .5, .42]), .6 * m(naso + [.002, .003, .010], .0065)); q = (P - boc) * [.5, .55, 1.9]; C = metti(C, H(labbra), .85 * np.exp(-(np.linalg.norm(q, axis=1) / .0155) ** 4)[:, None])
        ru = getattr(s, 'rughe', .3); scu = np.array([.34, .20, .22]); avanti = P[:, 0] > naso[0] - .075      # rughe dipinte: fronte, tra le ciglia, ai lati della bocca, palpebre
        for i, dz in enumerate((.040, .051, .062)): L = np.exp(-((P[:, 2] - hz - dz - .004 * np.cos(P[:, 1] / .018 + i) - .012 * abs(P[:, 1]) * (i - 1)) / .0016) ** 2) * np.clip((.046 - abs(P[:, 1])) / .012, 0, 1) * avanti * te; C = metti(C, C * scu * 1.6, (.75 * ru * L)[:, None])
        for y in (1, -1):
            seg = lambda A, B, r: np.exp(-(np.linalg.norm(((P - A) - np.clip(((P - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1)[:, None] * (B - A)) * [.35, 1, 1], axis=1) / r) ** 2) * te
            C = metti(C, C * scu * 1.5, (.80 * (.35 + .65 * ru) * seg(np.array([naso[0] - .022, y * .020, naso[2] + .004]), np.array([naso[0] - .034, y * .034, boc[2] - .006]), .0032))[:, None]); C = metti(C, C * scu * 1.7, (.6 * ru * seg(np.array([naso[0] - .02, y * .008, hz + .014]), np.array([naso[0] - .018, y * .006, hz + .032]), .0022))[:, None]); C = metti(C, C * np.array([.62, .42, .50]), (.7 * (.3 + .7 * ru) * seg(np.array([naso[0] - .028, y * .020, hz - .016]), np.array([naso[0] - .040, y * .046, hz - .014]), .0045))[:, None]); C = metti(C, C * np.array([.60, .50, .50]), (.6 * (.3 + .7 * ru) * seg(np.array([naso[0] - .045, y * .050, hz - .035]), np.array([naso[0] - .050, y * .046, boc[2] - .002]), .011))[:, None])   # guancia scavata
        C[ma > .5] = H(pelle) * [.95, .8, .75] if guanti is None else H(guanti)
        dipingi(o, pelle, s.r, pelle=C, basso=0, bordo=.3, tocco=.08); s.punti = dict(naso=naso, boc=boc, mento=mento, hz=hz, top=top)
        # capelli e barba: calotte semplici, spinte in fuori
        nr = np.empty(len(P) * 3, np.float32); tmp = v.oggetto('t', P, s.fF); tmp.data.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3); bpy.data.objects.remove(tmp); te = te & s.esterni(P, c.g('head')); fz = hz + (top - hz) * attaccatura; ear = c.g('head')[0] + .035
        cap = te & ((P[:, 2] > fz - .02 * (1 - abs(P[:, 1]) / .07)) | (P[:, 0] < ear - .012) & (P[:, 2] > hz - .055 - lunghi) | (P[:, 0] < ear + .02) & (P[:, 2] > hz + .012)) ; [cap.__iand__(np.linalg.norm((P - k) * [1, 1, .8], axis=1) > .046) for k in [P[np.argmax(np.where(te & (abs(P[:, 2] - hz) < .05), P[:, 1] * y, -9))] for y in (1, -1)]]; s.calotta('capelli', P, nr, cap, .002 if coperti else folti, capelli)
        if barba: s.calotta('barba', P, nr, te & (P[:, 2] < boc[2] + .012) & (P[:, 2] > mento[2] - .012) & (P[:, 0] > ear - .005) & ~((abs(P[:, 1]) < .021) & (abs(P[:, 2] - boc[2]) < .0085)) | te & (P[:, 0] > ear) & (P[:, 0] < ear + .035) & (abs(P[:, 1]) > .05) & (P[:, 2] < hz) & (P[:, 2] > boc[2]), .010 + .02 * barba, capelli, giu=barba * .05)
        if baffi: s.calotta('baffi', P, nr, te & (abs(P[:, 1]) < .036) & (P[:, 2] > boc[2] + .003 - abs(P[:, 1]) * .25) & (P[:, 2] < naso[2] - .011 - abs(P[:, 1]) * .25) & (P[:, 0] > naso[0] - .05), .005 + .008 * baffi, capelli)
        s.occhi()
    def esterni(s, P, g):
        """Vero per i punti che si vedono da fuori: esclude orbite, narici e bocca."""
        b = v.rilievo(P, s.fF); d = (P - [g[0] + .02, 0, 0]) * [1, 1, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; return np.array([b.ray_cast(Vector((p + q * .0025).tolist()), Vector(q.tolist()), .15)[0] is None for p, q in zip(P, d)]) | (P[:, 2] > P[:, 2].max() - .03)
    def calotta(s, nome, P, nr, sel, d, col, giu=0):
        F = [f for f in s.fF if all(sel[i] for i in f)]
        if not F: return
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        A = np.array([(f[0], x) for f in F for x in f[1:]]); la = connected_components(coo_matrix((np.ones(len(A)), (A[:, 0], A[:, 1])), (len(P), len(P))))[1]; cn = np.bincount([la[f[0]] for f in F], minlength=la.max() + 1); F = [f for f in F if cn[la[f[0]]] > 40]                                    # via i ciuffi isolati
        if not F: return
        us = sorted({i for f in F for i in f}); ix = {k: i for i, k in enumerate(us)}; pr = v.oggetto('p', P[us], [[ix[i] for i in f] for f in F]); sp = (1 - .92 * orlo(pr, 4))[:, None]; bpy.data.objects.remove(pr); Q = P[us] + nr[us] * d * sp
        if giu: t = np.clip((s.punti['boc'][2] - P[us][:, 2]) / .05, 0, 1); Q[:, 2] -= giu * t * sp[:, 0]; Q[:, 0] += giu * .25 * t * sp[:, 0]
        o = v.oggetto(nome, Q, [[ix[i] for i in f] for f in F]); m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 3; v.cotto(o); rigido(s.c, o); s.pezzi.append(o); dipingi(o, col, s.r, basso=.15, tocco=.28, bordo=1.0); return o
    def occhi(s):
        V, F, U, uv, m, _ = s.c.pezzo('eyes_low-poly') if (__import__('pathlib').Path(__file__).parent.parent / 'corpi/dati/proxies/eyes_low-poly.pack').exists() else s.c.pezzo('eyes_high-poly'); o = v.oggetto('occhi', V, [f for f, _ in s.c.pulite(F, U)]); A, t = s.c.G['head']; Q = (V - t) @ A; C = np.tile(H('#a79d90'), (len(V), 1))
        for y in (1, -1): k = np.sign(Q[:, 1]) == y; e = Q[k]; ce = (e.min(0) + e.max(0)) / 2; ra = np.ptp(e[:, 0]) / 2; q = np.linalg.norm((Q - ce - [ra, 0, 0])[:, 1:], axis=1); C[k & (q < ra * .55) & (Q[:, 0] > ce[0])] = H('#2a2622')
        s.pezzi.append(o); colora(o, C, True)
    def testa_giri(s, agio, giu, su=.0, passo=.012, taglio=None):
        """Anelli attorno alla testa, da giu (quota) alla cima: base di cappelli e fazzoletti."""
        c = s.c; P = c.riposo[:c.pelle][s.gruppo(*s.TESTA) > .5]; an = []; ce = c.g('head')[:2] + [.022, 0]; top = P[:, 2].max()
        for z in np.arange(giu, top - .004, passo): Q = P[abs(P[:, 2] - z) < .012]; an.append(v.anello(Q, np.array([*ce, z]), v.X, v.Y, agio(z)))
        return an, top
    def copricapo(s, tipo, col, **k):
        c = s.c; p = s.punti; hz, top = p['hz'], p['top']; g = c.g('head'); N = v.N; ce = np.array([g[0] + .022, 0, 0])
        def chiudi(an, nome, tappo=True):
            V = np.concatenate(an); F = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(an) - 1) for j in range(N)]; V = np.concatenate([V, an[-1].mean(0)[None]]); F += [((len(an) - 1) * N + j, (len(an) - 1) * N + (j + 1) % N, len(V) - 1) for j in range(N)]; return v.oggetto(nome, V, F)
        def giro(z, agio, incl=0, sx=1, sy=1): an, _ = s.testa_giri(lambda _: agio, hz + .035, passo=9); a = an[0].copy(); a[:, 2] = z - (a[:, 0] - ce[0]) * incl; q = np.array([ce[0], 0, 0]); a[:, :2] = q[:2] + (a[:, :2] - q[:2]) * [sx, sy]; return a
        b = hz + .040; al = top - b                             # al: quanto cranio resta sopra la fascia
        if tipo == 'papacha':                                              # soldati: agnello grigio, alta
            o = chiudi([giro(b - .004, .012), giro(b + .03, .024), giro(b + al * .75, .026), giro(b + al + .035, .018, sx=.97), giro(b + al + .05, .0, sx=.7, sy=.7)], 'papacha'); m = o.modifiers.new('u', 'SUBSURF'); m.levels = 2; v.cotto(o); V = v.punti(o); v.metti(o, V + normali(o) * (s.r.normal(0, .0035, len(V)))[:, None]); rigido(c, o); dipingi(o, col, s.r, basso=.2, tocco=.35, bordo=.9)
            A, t = c.G['head']; q = A @ np.array([ce[0] + .118, 0, b + .06]) + t; s.palla(q, .012, k.get('fregio', '#c9b98c'))
        elif tipo in ('berretto', 'marinaio'):
            mar = tipo == 'marinaio'; inc = .16; hh = al * .55 if mar else al * .42; an = [giro(b, .008, inc), giro(b + hh, .010, inc)]; lar = 1.18 if mar else 1.24; an += [giro(b + hh + .012, .012, inc, lar, lar), giro(max(b + hh + .03, top + .006), .010, inc, lar, lar), giro(max(b + hh + .042, top + .018), .0, inc, .8, .8)]; o = chiudi(an, tipo); V = v.punti(o); m = o.modifiers.new('u', 'SUBSURF'); m.levels = 2; v.cotto(o); V = v.punti(o); zz = V[:, 2] + (V[:, 0] - ce[0]) * inc
            if not mar: V[:, 2] -= np.clip((V[:, 0] - ce[0]) / .13, 0, 1) * .014 * (zz > b + hh); V += s.r.normal(0, .0003, V.shape); v.metti(o, V)
            rigido(c, o); fa = zz < b + hh - .002; C = np.tile(H(col), (len(V), 1)); C[fa] = H(k.get('fascia', col)) * (1 if mar else .75); dipingi(o, col, s.r, pelle=C, basso=.1, linee=np.clip(1 - abs(zz - b - hh - .012) / .004, 0, 1) * (.5 if not mar else .8))
            if not mar: s.visiera(b, inc, k.get('visiera', '#1a1817'), ce)
            else:
                A, t = c.G['head']
                for y in (-.016, .016): q = np.array([ce[0] - .105, y, b + .01]); s.asta(A @ q + t, A @ (q + [-.05, y * 1.5, -.16]) + t, .011, .013, k.get('nastro', '#1a1c22'), 6, piatta=.25)
        elif tipo == 'bombetta':
            o = chiudi([giro(b + .004, .006, .05), giro(b + .001, .006, .05), giro(b - .001, .030, .05), giro(b + .008, .041, .05), giro(b + .013, .042, .05), giro(b + .005, .030, .05), giro(b + .005, .010, .05), giro(b + .012, .009, .05), giro(b + al * .6, .012, .05), giro(b + al + .010, .004, .05), giro(b + al + .030, -.004, .05, .82, .82), giro(b + al + .036, 0, .05, .5, .5)], 'bombetta'); V0 = v.punti(o); m = o.modifiers.new('u', 'SUBSURF'); m.levels = 2; v.cotto(o); V = v.punti(o); rigido(c, o); dipingi(o, col, s.r, basso=0, bordo=1.4, scuri=np.clip(1 - abs(V[:, 2] + (V[:, 0] - ce[0]) * .05 - b - .022) / .010, 0, 1) * (np.linalg.norm(V[:, :2] - ce[:2], axis=1) < .125))
        elif tipo == 'fazzoletto':
            aper = k.get('fronte', .060); an, tp = s.testa_giri(lambda z: .013 + .030 * np.clip((p['mento'][2] + .03 - z) / .09, 0, 1), c.g('neck01')[2] - .004); an.append(an[-1] * .5 + np.array([*an[-1].mean(0)[:2], tp + .010]) * .5); V, F = v.tubo(an); o = v.cuci('fazzoletto', [(V, F)], .008); m = o.modifiers.new('l', 'SMOOTH'); m.iterations = 3; m.factor = .5; v.cotto(o); V = v.punti(o); aa = np.arctan2(V[:, 1], V[:, 0] - ce[0]); rx = np.clip((hz + .05 - V[:, 2]) / .12, 0, 1); pg = (.0055 * np.sin(aa * 9 + V[:, 2] * 38) + .0035 * np.sin(aa * 17 - V[:, 2] * 60 + 1)) * (.25 + .75 * rx) * np.clip((abs(aa) - .75) / .6, .06, 1); V[:, 0] += pg * np.cos(aa); V[:, 1] += pg * np.sin(aa); v.metti(o, V)      # pieghe larghe, come nelle foto del 1917
            z1, z0 = hz + aper, p['mento'][2] + .008; zc, hh = (z1 + z0) / 2, (z1 - z0) / 2; v.taglia(o, lambda C, M: (C[:, 0] > ce[0] + .02) & ((C[:, 1] / .074) ** 2 + ((C[:, 2] - zc) / hh) ** 2 < 1) | (C[:, 2] < c.g('neck01')[2] + .006)); V = v.punti(o); bo = orlo(o, 1) * (V[:, 0] > ce[0] + .01) * (V[:, 2] > z0 - .02); e = np.sqrt((V[:, 1] / .074) ** 2 + ((V[:, 2] - zc) / hh) ** 2); k1 = (bo == 1) & (e > .6); V[k1, 1] /= e[k1]; V[k1, 2] = zc + (V[k1, 2] - zc) / e[k1]; v.metti(o, V); V = v.punti(o); V[:, 0] -= np.clip((hz + .02 - V[:, 2]) / .1, 0, 1) * np.clip((ce[0] + .02 - V[:, 0]) / .06, 0, 1) * .03; v.metti(o, V); li = orlo(o, 2); m = o.modifiers.new('so', 'SOLIDIFY'); m.thickness = .005; m.offset = 1; li = np.concatenate([li, li]); v.cotto(o); li = li if len(li) == len(o.data.vertices) else None
            rigido(c, o); dipingi(o, col, s.r, basso=.25, tocco=.14, linee=None if li is None else li * k.get('orlo', .5), bordo=.9); A, t = c.G['head']; q = np.array([p['mento'][0] - .022, 0, p['mento'][2] - .030]); s.palla(A @ q + t, .019, col)
            B, u = c.G['spine01']; zf = s.collo - .13; Bk = c.riposo[:c.pelle]; k = (abs(Bk[:, 2] - zf) < .03) & (abs(Bk[:, 1]) < .1); giu = B @ np.array([Bk[k][:, 0].min() - .055, 0, zf]) + u; zz = c.g('neck03')[2] - .005; nu = [A @ np.array([ce[0] - .062 - .040 * math.cos(y * 1.2), y * .088, zz]) + t for y in np.linspace(-1, 1, 7)]   # la punta dietro, sulle spalle
            G = [a * (1 - f) + (giu + (a - np.mean(nu, 0)) * .32) * f + np.array([-.020 * math.sin(f * 3.14), 0, 0]) for f in np.linspace(0, 1, 6) for a in nu]; pu = v.oggetto('punta', G, [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(5) for j in range(6)]); m = pu.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; m.offset = 0; m = pu.modifiers.new('u', 'SUBSURF'); m.levels = 1; v.cotto(pu); s.pezzi.append(pu); dipingi(pu, col, s.r, basso=.25, linee=np.clip(.75 * orlo(pu, 0), 0, 1))
            for y in (-1, 1): s.asta(A @ q + t, A @ (q + [.022, y * .05, -.085]) + t, .012, .024, col, 8, piatta=.3)
        s.pezzi.append(o); return o
    def visiera(s, b, inc, col, ce):
        t = np.linspace(-1.05, 1.05, 15); R = [np.stack([ce[0] + r * np.cos(t) * 1.02, r * np.sin(t) * .86, b + .004 - (r * np.cos(t)) * inc - (r - .09) * .55 * np.cos(t)], 1) for r in (.095, .118, .140 )]; V = np.concatenate(R); o = v.oggetto('visiera', V, [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(2) for j in range(14)]); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .005; v.cotto(o); rigido(s.c, o); s.pezzi.append(o); dipingi(o, col, s.r, basso=0, lucido=True, bordo=1.5)
    def scialle(s, col, giu=.34, frangia=None):
        """Grande scialle sulle spalle, incrociato davanti."""
        c = s.c; base = s.collo - giu; o = v.cuci('scialle', [v.busto(c, s.collo + .035, base, lambda z: .055 + max(0, s.collo - .1 - z) * .10)] + [v.manica(c, l, lambda t: .05) for l in 'LR'], .017); a = c.g('upperarm01.L'); d = c.g('lowerarm01.L') - a; L = np.linalg.norm(d); d /= L; m = np.array([1, -1, 1])
        v.taglia(o, lambda C, N: (C[:, 2] < base + .015 + .10 * np.clip(abs(C[:, 1]) / .2, 0, 1) - .10 * (C[:, 0] < 0) * np.clip(1 - abs(C[:, 1]) / .2, 0, 1)) | (C[:, 2] > s.collo + .022) | ((C - a) @ d > L * .72) & (C[:, 1] > .1) | ((C - a * m) @ (d * m) > L * .72) & (C[:, 1] < -.1)); V = v.punti(o); W = v.liscia(v.pesi(c, V), v.facce(o)); v.metti(o, c.pelle_su(V, W)); [v.fuori(o, q, .012) for q in s.pezzi if q.name.startswith('cappotto')]; v.cade(o, np.clip((V[:, 2] - s.collo + .05) / .03, 0, 1), 22, piega=1.5); s.pezzi.append(o); fr = V[:, 0] > .02; ln = np.clip(1 - abs(V[:, 1] * .8 + (V[:, 2] - s.collo + .12)) / .012, 0, 1) * fr; return dipingi(o, col, s.r, linee=orlo(o, 2) * .5, scuri=ln * .8, basso=.35)
    def finisci(s, girata=0, pos=(0, 0, 0)):
        bpy.data.objects.remove(s.corpo); A = rot((0, 0, 1), girata)
        for o in s.pezzi:
            if o.name.startswith(('cappotto', 'gonna', 'scialle', 'calzoni')): m = o.modifiers.get('sp') or o.modifiers.new('sp', 'SOLIDIFY'); m.thickness = .007; m.offset = 1
            for m in list(o.modifiers):
                if m.type == 'COLLISION': o.modifiers.remove(m)
        for i, o in enumerate(s.pezzi): v.cotto(o); a = o.data.attributes.new('pezzo', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), classe(o.name) * 100 + i % 100, np.float32))
        ULTIMA[0] = s; s.nomi_pezzi = [o.name.split('.')[0] for o in s.pezzi]
        dg = {}; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in s.pezzi]; bpy.context.view_layer.objects.active = s.pezzi[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = s.nome; o['persona'] = 1; o['asset'] = 'persona'; v.metti(o, v.punti(o) @ A.T.astype(np.float32) + np.array(pos, np.float32)); return o
