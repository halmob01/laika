"""Una scena è un file JSON: tema, luce, camera, oggetti e gruppi di persone. Qui non c'è nessun contenuto storico."""
import json, math, random
import bpy
from mathutils import Matrix, Vector
from . import base, edifici, figure, oggetti
from .base import Forma, imposta, lin

ASSET = {n: getattr(m, n) for m, el in ((edifici, 'edificio ciminiera ponte'), (oggetti, 'lampione tram carro cavallo barricata colonna_manifesti albero binari cumulo cavi striscione bandiera fumo braciere discesa ghiaccio_tagliato'), (figure, 'figura')) for n in el.split()}

def lastra(nome='lastra', punti=(), spessore=.2, mat='strada', seme=0):
    F = Forma(nome); n = len(punti); F.grezzo([(x, y, -spessore) for x, y in punti] + [(x, y, 0) for x, y in punti], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat); return F.oggetto()
def muretto(nome='muretto', lung=20, alt=1.0, sotto=0, mat='pietra', seme=0):
    F = Forma(nome, seme, .01); F.scatola(lung / 2, 0, -sotto, lung, .55, sotto + alt - .12, mat + '#blocchi'); F.scatola(lung / 2, 0, alt - .12, lung, .75, .16, mat); [F.scatola(i * 5, 0, -sotto, .8, .8, sotto + alt + .2, mat + '#blocchi') for i in range(int(lung / 5) + 1)]; return F.oggetto()
def macerie(nome='macerie', larg=6, prof=3, n=120, muro='mattone', seme=0): F = Forma(nome, seme); edifici.macerie_in(F, 0, 0, larg, prof, n, muro); return F.oggetto()
ASSET.update(lastra=lastra, muretto=muretto, macerie=macerie)

def crea(nome, pos=(0, 0, 0), rz=0, sc=1, neve=None, usura=None, tracce=None, **p):
    prima = dict(base.STATO); imposta(neve=neve, usura=usura, tracce=tracce); o = ASSET[nome](**{k: tuple(map(tuple, v)) if k == 'punti' else v for k, v in p.items()}); base.STATO.clear(); base.STATO.update(prima)
    o.matrix_world = Matrix.Translation((*pos, 0)[:3]) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(sc, 4); o['asset'] = nome; return o

class Folla:
    """Poche figure diverse, ripetute con giri, misure e colori cambiati."""
    COL = dict(capo=['scialle_a', 'scialle_a', 'scialle_a', 'carta', 'stoffa_a', 'stoffa_b', 'scialle_c', 'stoffa_d', 'scialle_b'], busto=['stoffa_a', 'stoffa_a', 'stoffa_b', 'stoffa_c', 'stoffa_d'], gonna=['stoffa_a', 'stoffa_b', 'stoffa_c'])
    def __init__(s, seme, vere=True): s.vere = vere; s.r = random.Random(seme); s.modelli = {}; s.n = 0; s.posti = []
    def vera(s, x, y, z, rz, ruolo, posa, mano=None, e=None):
        """Persona vera dalla cartella persone/, se quel ruolo esiste."""
        from pathlib import Path
        D = Path(__file__).parent.parent / 'persone'; q = s.r.choice; ruolo = q(['operaia', 'operaio']) if ruolo == 'bambino' else ruolo
        p = {'cammina': ['cammina', 'cammina2', 'cammina_ferme', 'cammina2_ferme'], 'corre': ['cammina', 'cammina2', 'cammina_ferme'], 'porta': ['cammina2', 'cammina', 'cammina_ferme'], 'grida': ['grida', 'base'], 'braccia_alte': ['grida'], 'infreddolito': ['infreddolito'], 'fermo': ['infreddolito', 'base'], 'parla': ['base', 'infreddolito'], 'regge': ['regge']}.get(posa, ['base']); c = [f for f in (D / f'{ruolo}_{k}.blend' for k in (['regge'] if mano == 'bandiera' else p)) if f.exists()] or [D / f'{ruolo}_base.blend']
        if not c[0].exists(): return False
        f = q(c)
        if f.stem not in s.modelli:
            with bpy.data.libraries.load(str(f)) as (_, a): a.objects = [f.stem]
            s.modelli[f.stem] = a.objects[0].data
            for m in a.objects[0].data.materials:
                for g in m.node_tree.nodes:
                    if g.type == 'MAP_RANGE': g.inputs[3].default_value, g.inputs[4].default_value = 1.05, 1.6      # quanto variano da persona a persona
        o = bpy.data.objects.new('persona', s.modelli[f.stem]); bpy.context.scene.collection.objects.link(o); e = e or s.r.uniform(.95, 1.05); g = rz + s.r.gauss(0, .1); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(g, 4, 'Z') @ Matrix.Scale(e, 4); o['persona'] = 1; s.n += 1; s.posti.append((x, y))
        if mano == 'bandiera': b = crea('bandiera', (0, 0, 0), seme=s.n); b.matrix_world = o.matrix_world @ Matrix.Translation((.42, 0, 0))
        return True
    def metti(s, x, y, z, rz, ruolo, posa, mano=None):
        if s.vere and s.vera(x, y, z, rz, ruolo, posa, mano): return
        v = s.r.randrange(8); k = (ruolo, posa, mano, v)
        if k not in s.modelli:
            q = random.Random(str(k)); c = {} if ruolo in ('soldato', 'marinaio') else {a: q.choice(b) for a, b in s.COL.items() if a in figure.RUOLI[ruolo] and not (a == 'capo' and ruolo not in ('operaia', 'anziana'))}
            if ruolo in ('operaio', 'soldato', 'borghese'): c.update(q.choice([{'barba': 'barba'}, {'baffi': 'barba'}, {'baffi': 'barba'}, {}]))
            if ruolo == 'soldato' and v > 5: c.update(testa='visiera', capo='divisa')
            if ruolo == 'operaia' and q.random() < .12: c['grembiule'] = q.choice(['scialle_a', 'stoffa_d'])
            o = figure.figura('_'.join(map(str, k)), ruolo, posa, mano, **c); s.modelli[k] = o.data; bpy.data.objects.remove(o)
        o = bpy.data.objects.new('persona', s.modelli[k]); bpy.context.scene.collection.objects.link(o); e = s.r.uniform(.94, 1.06); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz + s.r.gauss(0, .1), 4, 'Z') @ Matrix.Scale(e, 4); o['persona'] = 1; s.n += 1; s.posti.append((x, y))
    def gruppo(s, tipo, n=10, percorso=None, larghezza=3, z=0, ruoli=('operaia',), pose=('fermo',), mani=(None,), guarda=None, file=1, passo=.7, minimo=.55):
        r = s.r; P = [Vector(p) for p in percorso]; tr = [(a, b, (b - a).length) for a, b in zip(P, P[1:])]; tot = sum(t[2] for t in tr)
        def su(u):
            for a, b, l in tr:
                if u <= l or b is P[-1]: d = (b - a).normalized(); return a + d * u, d
                u -= l
        fatti = 0; prove = 0
        while fatti < n and prove < n * 60:
            prove += 1
            if tipo == 'folla': q, d = su(r.random() * tot); q = q + Vector((-d.y, d.x)) * r.uniform(-.5, .5) * larghezza
            else: q, d = su(min(tot, (fatti // file) * passo)); q = q + Vector((-d.y, d.x)) * ((fatti % file) * larghezza + (r.gauss(0, .13) if tipo == 'coda' else 0)) + d * (r.gauss(0, .1) if tipo == 'coda' else 0)
            if tipo == 'folla' and any((q.x - a) ** 2 + (q.y - b) ** 2 < minimo ** 2 for a, b in s.posti): continue
            g = math.atan2(d.y, d.x) if guarda is None else math.radians(guarda); s.metti(q.x, q.y, z, g + (r.gauss(0, .35) if tipo != 'fila' else 0), r.choice(ruoli), r.choice(pose), r.choice(mani)); fatti += 1

def camera(cx, cy, cz, larg, az=-45, el=35.0, dist=260):
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); bpy.context.scene.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = larg; c.data.clip_end = 900; c.location = Vector((cx, cy, cz)) + d * dist; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.camera = c; return c
def luce(sole, cielo):
    a, e = math.radians(sole['az']), math.radians(sole['el']); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o = bpy.data.objects.new('sole', bpy.data.lights.new('sole', 'SUN')); bpy.context.scene.collection.objects.link(o); o.data.energy = sole['forza']; o.data.color = lin(sole['colore'])[:3]; o.data.angle = math.radians(sole.get('morbido', 2)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('cielo'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(cielo['colore']); b.inputs[1].default_value = cielo['forza']
def lampada(pos, colore='#ffa24a', watt=120, r=.25):
    o = bpy.data.objects.new('lampada', bpy.data.lights.new('lampada', 'POINT')); bpy.context.scene.collection.objects.link(o); o.data.energy = watt; o.data.color = lin(colore)[:3]; o.data.shadow_soft_size = r; o.location = pos

def costruisci(S):
    bpy.ops.wm.read_factory_settings(use_empty=True); imposta(tema=S['tema'], neve=S.get('neve', 0), usura=S.get('usura', .5)); luce(S['sole'], S['cielo'])
    for c in S['cose']:
        c = {k: v for k, v in c.items() if k[0] != '_'}; n = c.pop('asset'); rip = c.pop('ripeti', None)
        for i in range(rip[0] if rip else 1): q = dict(c); p = (*q.get('pos', (0, 0, 0)), 0)[:3]; q['pos'] = tuple(p[j] + (i * rip[1][j] if rip else 0) for j in range(3)); q.setdefault('seme', i + 1) if n != 'cavi' else None; crea(n, **q)
    F = Folla(S.get('seme', 1), S.get('persone_vere', True)); [F.vera(*q['pos'][:2], (*q['pos'], 0)[2], math.radians(q.get('rz', 0)), q['ruolo'], q.get('posa', 'base')) for q in S.get('persone', [])]; [F.gruppo(**{k: v for k, v in g.items() if k[0] != '_'}) for g in S.get('gruppi', [])]; [lampada(**l) for l in S.get('lampade', [])]
    print('persone:', F.n, 'oggetti:', len(bpy.data.objects), flush=True); return F
def leggi(f): return json.loads(open(f).read())
