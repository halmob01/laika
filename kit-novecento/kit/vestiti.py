"""Abiti cuciti addosso al corpo: si costruisce il volume del capo a riposo, lo si mette in posa con il corpo e poi la stoffa cade davvero (simulazione)."""
import math
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

def oggetto(nome, V, F, liscio=True):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.polygons.foreach_set('use_smooth', [liscio] * len(me.polygons)); me.update(); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o
def punti(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def metti(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def facce(o): return [tuple(p.vertices) for p in o.data.polygons]
def cotto(o):
    """Applica i modificatori."""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o

N = 40; ANG = np.linspace(0, 2 * np.pi, N, endpoint=False)
def anello(P, c, u, w, agio):
    """Contorno convesso dei punti P attorno a c nel piano u, w, allargato di agio."""
    q = np.stack([(P - c) @ u, (P - c) @ w], 1); d = np.stack([np.cos(ANG), np.sin(ANG)], 1); r = (q @ d.T).max(0) + agio; r = np.minimum(r, .5 * (np.roll(r, 1) + np.roll(r, -1)) + .01)
    return c + (r * d[:, 0])[:, None] * u + (r * d[:, 1])[:, None] * w
def tubo(anelli): 
    V = np.concatenate(anelli); n = len(anelli); F = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(n - 1) for j in range(N)] + [tuple(range(N))[::-1], tuple(range((n - 1) * N, n * N))]; return V, F
X, Y, Z = np.eye(3)
def busto(c, su, giu, agio, passo=.03):
    """Volume di tronco e gonna. agio(z01) -> (agio, svasatura) con z01 = quota in metri."""
    B = c.riposo[:c.pelle]; W = c.W[:c.pelle]; br = [i for i, n in enumerate(c.nomi) if any(k in n for k in ('arm', 'wrist', 'finger', 'metacarpal'))]; ok = W[:, br].sum(1) < .25; T = B[ok]; te = [i for i, n in enumerate(c.nomi) if n.startswith(('head', 'jaw', 'special', 'temporalis', 'levator', 'oris', 'orbicularis', 'risorius', 'tongue', 'eye'))]; T = T[W[ok][:, te].sum(1) < .3]; an = []
    for z in np.arange(giu, su + 1e-6, passo):
        P = T[abs(T[:, 2] - z) < .03]; cc = np.array([P[:, 0].min() * .5 + P[:, 0].max() * .5, 0, z]) if len(P) else cc; cc[2] = z; an.append(anello(P, cc.copy(), X, Y, agio(z)))
    return tubo(an)
def manica(c, lato, agio, fine=.0, passo=.03):
    a, b, w = c.g(f'upperarm01.{lato}'), c.g(f'lowerarm01.{lato}'), c.g(f'wrist.{lato}'); W = c.W[:c.pelle]; ba = [i for i, n in enumerate(c.nomi) if n.endswith(lato) and any(k in n for k in ('arm', 'shoulder01', 'wrist', 'metacarpal'))]; P = c.riposo[:c.pelle][W[:, ba].sum(1) > .5]; an = []; a0 = a + (a - b) * .12; w = w + (w - b) / np.linalg.norm(w - b) * fine
    L1, L2 = np.linalg.norm(b - a0), np.linalg.norm(w - b); n = int((L1 + L2) / passo)
    for i in range(n + 1):
        t = i / n * (L1 + L2); p = a0 + (b - a0) * t / L1 if t < L1 else b + (w - b) * (t - L1) / L2; f = np.clip((t - L1) / .12 + .5, 0, 1); d = (b - a0) / L1 * (1 - f) + (w - b) / L2 * f; d /= np.linalg.norm(d); u = np.cross(d, X); u /= np.linalg.norm(u); v = np.cross(d, u); Q = P[(abs((P - p) @ d) < .025) & (np.linalg.norm(P - p, axis=1) < .13)]
        if len(Q) < 5: Q = p[None]; 
        an.append(anello(Q, p, u, v, agio(i / n)))
    V, F = tubo(an); return V, [f[::-1] for f in F] if np.linalg.det(np.stack([u, v, d])) < 0 else F
def cuci(nome, pezzi, passo=.016):
    """Fonde i volumi in un'unica pelle regolare."""
    bm = bmesh.new()
    for V, F in pezzi: vs = [bm.verts.new(tuple(map(float, v))) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nome); bm.to_mesh(me); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = passo; m.use_smooth_shade = True; cotto(o); s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 4; return cotto(o)
def taglia(o, via):
    """via(centri, normali) -> facce da togliere (orlo, polsi, collo)."""
    n = len(o.data.polygons); C = np.empty(n * 3, np.float32); o.data.polygons.foreach_get('center', C); M = np.empty(n * 3, np.float32); o.data.polygons.foreach_get('normal', M); k = via(C.reshape(-1, 3), M.reshape(-1, 3)); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(k)[0]], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def pesi(c, V, gonna=None):
    """Pesi copiati dal corpo; gonna: quota sotto la quale il capo segue il bacino più che le gambe."""
    kd = KDTree(c.pelle); [kd.insert(tuple(p), i) for i, p in enumerate(c.riposo[:c.pelle].tolist())]; kd.balance(); W = np.zeros((len(V), len(c.nomi)), np.float32)
    for i, p in enumerate(V.tolist()):
        for _, j, d in kd.find_n(p, 6): W[i] += c.W[j] / (d + .01)
    W /= W.sum(1, keepdims=True)
    if gonna: t = np.clip((gonna - V[:, 2]) / .12, 0, 1) * .55; W *= (1 - t)[:, None]; W[:, c.nomi.index('root')] += t
    return W
def liscia(W, F, n=3):
    E = np.array([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]); g = np.bincount(E[:, 0], minlength=len(W)) + np.bincount(E[:, 1], minlength=len(W))
    for _ in range(n): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); W = .4 * W + .6 * S / np.maximum(g, 1)[:, None]
    return W
def ostacolo(o, spess=.004): m = o.modifiers.new('urto', 'COLLISION'); o.collision.thickness_outer = spess; o.collision.thickness_inner = .02; o.collision.cloth_friction = 12
def cade(o, tiene, fotogrammi=36, massa=.35, piega=1.2, tenuta=15, restringi=0, vento=None):
    """Simula la stoffa. tiene: per vertice, 0 libero - 1 fermo."""
    g = o.vertex_groups.new(name='tiene'); [g.add([i], float(w), 'REPLACE') for i, w in enumerate(tiene) if w > .01]; m = o.modifiers.new('stoffa', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = massa; s.tension_stiffness = s.compression_stiffness = tenuta; s.shear_stiffness = 5; s.bending_stiffness = piega; s.tension_damping = s.compression_damping = 8; s.air_damping = 2; s.vertex_group_mass = 'tiene'; s.pin_stiffness = 1; s.shrink_min = restringi
    k = m.collision_settings; k.use_collision = True; k.distance_min = .004; k.collision_quality = 3; k.use_self_collision = False; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = fotogrammi; m.point_cache.frame_start = 1; m.point_cache.frame_end = fotogrammi
    for f in range(1, fotogrammi + 1): sc.frame_set(f)
    cotto(o); o.vertex_groups.clear(); sc.frame_set(1); return o
def rilievo(V, F): return BVHTree.FromPolygons([tuple(map(float, v)) for v in V], [tuple(map(int, f)) for f in F])
def fuori(o, sotto, d=.004):
    """Spinge il capo fuori da ciò che copre, dove lo attraversa."""
    V = punti(o); b = rilievo(punti(sotto), facce(sotto))
    for i, p in enumerate(V):
        q, n, _, dist = b.find_nearest(Vector(p.tolist()), .06)
        if q is not None and (Vector(p.tolist()) - q).dot(n) < d: V[i] = q + n * d
    metti(o, V)
def spessore(o, s=.006, sub=1): m = o.modifiers.new('sp', 'SOLIDIFY'); m.thickness = s; m.offset = 1; [setattr(o.modifiers.new('su', 'SUBSURF'), a, sub) for a in ('render_levels',)]; return o
