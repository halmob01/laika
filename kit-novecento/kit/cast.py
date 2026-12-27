"""I personaggi. Ogni ricetta è un corpo, una posa, abiti e colori: copiala e cambia due righe per averne un altro."""
from .persone import Persona as _Persona
import random
# Caratteri: tratti spinti e una sola emozione per volto (vedi RIFERIMENTI.md). Un po' di asimmetria sempre.
_E = 'expression/units/caucasian/'
def _esp(**k): return {_E + a.replace('_', '-'): w for a, w in k.items()}
CARATTERI = dict(
    operaio=({'nose/nose-scale-vert': .75, 'nose/nose-scale-depth': .7, 'nose/nose-hump': 1, 'nose/nose-width2': .5, 'cheek/*-cheek-inner': -.9, 'cheek/*-cheek-volume': -.7, 'cheek/*-cheek-bones': .9, 'ears/*-ear-scale': .7, 'eyes/*-eye-bag': .8, 'mouth/mouth-angles': -.6, 'head/head-scale-vert': .35, 'eyebrows/eyebrows-trans': 0}, _esp(eyebrows_left_down=.55, eyebrows_right_down=.8, mouth_compression=.35), .55),
    operaia=({'nose/nose-scale-depth': .45, 'nose/nose-scale-vert': .3, 'nose/nose-hump': .35, 'cheek/*-cheek-bones': .8, 'cheek/*-cheek-inner': -.55, 'eyes/*-eye-bag': .4, 'mouth/mouth-angles': -.2, 'chin/chin-width': .25}, _esp(eyebrows_left_down=.45, eyebrows_right_down=.25, mouth_compression=.3), .15),
    anziana=({'nose/nose-scale-depth': .8, 'nose/nose-scale-vert': .6, 'nose/nose-volume': .5, 'cheek/*-cheek-inner': -1, 'cheek/*-cheek-volume': -.6, 'ears/*-ear-scale': .5, 'eyes/*-eye-bag': 1, 'mouth/mouth-angles': -.8, 'chin/chin-prominent': .6}, _esp(eyebrows_left_inner_up=.8, eyebrows_right_inner_up=.6, eye_left_slit=.3, eye_right_slit=.2), 1),
    soldato=({'nose/nose-scale-vert': .35, 'nose/nose-point-width': .7, 'nose/nose-volume': .5, 'ears/*-ear-scale': 1, 'ears/*-ear-wing': 1, 'cheek/*-cheek-inner': -.7, 'eyes/*-eye-scale': .3, 'neck/neck-scale-horiz': -.4, 'chin/chin-prominent': -.4}, _esp(eyebrows_left_inner_up=.9, eyebrows_right_inner_up=.65, mouth_parling=.25), .1),
    borghese=({'nose/nose-scale-horiz': .6, 'nose/nose-volume': 1, 'nose/nose-scale-depth': .3, 'ears/*-ear-lobe': 1, 'eyes/*-eye-bag': .9, 'mouth/mouth-angles': -.5}, _esp(eyebrows_left_up=.7, eyebrows_right_down=.4, eye_left_slit=.25, eye_right_slit=.3), .5),
    marinaio=({'nose/nose-scale-depth': .5, 'nose/nose-hump': .7, 'nose/nose-scale-horiz': .5, 'nose/nose-trans': 0, 'cheek/*-cheek-bones': .9, 'cheek/*-cheek-inner': -.6, 'chin/chin-width': .6, 'ears/*-ear-scale': .4, 'mouth/mouth-angles': -.3}, _esp(eyebrows_left_extern_up=.7, eyebrows_right_down=.8, eye_right_slit=.35, mouth_corner_puller=.2), .35))
def Persona(nome, corpo, posa, seme=1, **k):
    tr, es, ru = CARATTERI[nome]; tr = {a: w for a, w in tr.items() if w}; r = random.Random(seme * 7 + len(nome)); g = lambda: r.uniform(.8, 1.2) if seme != 1 else 1
    s = _Persona(nome, corpo | dict(tratti=corpo.get('tratti', {}) | {a: w * g() for a, w in tr.items()}, espressione={a: w * g() for a, w in es.items()}), posa | POSA, seme, **k); s.rughe = ru; return s

POSA = {}                                                               # posa imposta dall'esterno, si somma a quella della ricetta
P = lambda b, g, m, pa=.3: {f'{k}': v for k, v in zip(('braccio', 'avambraccio', 'mano', 'pugno'), (b, g, m, pa))}
def braccia(s, d): return {f'{k}.L': v for k, v in s.items()} | {f'{k}.R': v for k, v in d.items()}
def gambe(cl, gl, cr, gr, al=.35, ar=.45): return {'coscia.L': cl, 'gamba.L': gl, 'coscia.R': cr, 'gamba.R': gr, 'piede.L': (1, al, -.45), 'piede.R': (1, -ar, -.45)}

def operaio(seme=1, giacca='#8a4a28', **k):
    s = Persona('operaio', dict(sesso='male', eta=.45, muscoli=.65, peso=.35, altezza=1.76, tratti={'head/head-square': .6, 'nose/nose-hump': 1, 'nose/nose-scale-vert': .5, 'cheek/*-cheek-bones': .7, 'chin/chin-width': .5}), {'schiena': (12, 0, 0), 'collo': (4, 0, 0), 'testa': (-14, 0, -12)} | braccia(P((.1, .38, -1), (.30, -.05, -1), (.3, 0, -1), .5), P((.25, -.45, -.8), (.55, .1, .9), (.4, .2, 1), 1)) | gambe((.16, .16, -1), (-.05, .06, -1), (-.10, -.2, -1), (-.2, -.08, -1)), seme)
    s.stivali(); s.calzoni('#3f3b33'); s.colletto('#b9ae98', .045, .3, largo=.003, risvolto=False); s.cappotto(giacca, fine=.82, ampia=.05, bottoni='#2a2420', orli=.7); s.volto(baffi=1, **k); s.copricapo('berretto', '#2c3638'); return s.finisci()
def operaia(seme=2, giacca='#2f6a68', fazzoletto='#c9a13c', **k):
    s = Persona('operaia', dict(sesso='female', eta=.2, muscoli=.45, peso=.38, altezza=1.65, tratti={'head/head-oval': .5, 'cheek/*-cheek-bones': .7, 'nose/nose-point-width': .3}), {'schiena': (4, 0, 8), 'collo': (0, 0, 0), 'testa': (-16, 0, 6)} | braccia(P((.35, .8, .35), (.25, .1, 1), (.3, .1, 1), .15), P((-.1, -.6, -.9), (.6, .55, -.5), (.4, 1, -.3), .5)) | gambe((.22, .08, -1), (-.02, .02, -1), (-.16, -.1, -1), (-.3, -.04, -1)), seme)
    s.stivali(alti=.24); s.gonna('#4d3a33', linea=.5); s.colletto('#cfc4ae', .04, .3, largo=.003, risvolto=False); s.cappotto(giacca, fine=.84, agio=.018, ampia=.16, manica=.016, bottoni='#c9b98c', stretta='#2a2220', orli=.6); s.volto(pelle='#c09a86', capelli='#5a3a22', rosso=.55, rasatura=0, labbra='#9a4640', coperti=True, **k); s.copricapo('fazzoletto', fazzoletto); return s.finisci()
def anziana(seme=3, scialle='#8c6a2e', fazzoletto='#5c4a55', **k):
    s = Persona('anziana', dict(sesso='female', eta=1, muscoli=.3, peso=.6, altezza=1.55, tratti={'head/head-age': .8, 'nose/nose-hump': .6, 'nose/nose-point': -.7, 'chin/chin-prominent': .5}), {'schiena': (38, 0, 0), 'collo': (6, 0, 0), 'testa': (-30, 0, 10)} | braccia(P((.25, .3, -1), (.75, -.5, -.35), (.7, -.6, -.3), .6), P((.3, -.3, -1), (.8, .45, -.25), (.7, .6, -.3), .6)) | gambe((.1, .08, -1), (-.12, .02, -1), (.02, -.08, -1), (-.15, -.02, -1)), seme)
    s.stivali('#4a4038', alti=.2); s.gonna('#34383f', ampia=.12, linea=0); s.cappotto('#4a4148', fine=.62, agio=.022, manica=.018, bavero=False, collo=0, orli=.2); s.scialle(scialle); s.volto(pelle='#b0907e', capelli='#8b8680', rosso=.75, rasatura=0, labbra='#7a4a44', coperti=True, **k); s.copricapo('fazzoletto', fazzoletto, fronte=.03)
    import numpy as np; a = (s.palmo('L') + s.palmo('R')) / 2; q = a + np.array([.02, 0, -.16]); s.asta(q + [0, 0, -.09], q + [0, 0, .06], .10, .135, '#8a6a42', 14); s.asta(q + [0, 0, .055], q + [0, 0, .062], .14, .14, '#b08e5c', 14)
    for y in (-1, 1): s.asta(q + [0, y * .12, .06], a + [0, y * .02, .0], .007, .007, '#8a6a42', 6)
    return s.finisci()
def soldato(seme=4, cappotto='#6e6a58', **k):
    s = Persona('soldato', dict(sesso='male', eta=.12, muscoli=.5, peso=.3, altezza=1.74, tratti={'head/head-oval': .6, 'ears/*-ear-scale': .5, 'nose/nose-point': .4}), {'schiena': (6, 3, 0), 'collo': (8, 0, 0), 'testa': (-6, 0, 22)} | braccia(P((.25, .35, -1), (.8, -.45, -.15), (.6, -.8, 0), .8), P((-.15, -.4, -1), (.7, .35, -.6), (.8, .3, -.5), .8)) | gambe((.04, .12, -1), (-.05, .03, -1), (-.02, -.18, -1), (-.1, -.06, -1)), seme)
    s.stivali(); s.calzoni('#4c4a3c'); s.cappotto(cappotto, fine=.38, agio=.026, ampia=.13, stretta='#4a3020', bottoni='#a8935a', orli=.45); s.volto(pelle='#b8937f', capelli='#4a3524', rosso=.8, rasatura=.12, **k); s.copricapo('papacha', '#6d6b69')
    import numpy as np; a, b = s.palmo('R'), s.palmo('L'); d = (b - a) / np.linalg.norm(b - a); n = [0, 0, 1.] - d * d[2]; n /= np.linalg.norm(n); u = np.cross(d, n); s.scatola(a - d * .20 - n * .035, (d, u, n), (.15, .017, .042), '#6b4226'); s.scatola(a + d * .22, (d, u, n), (.32, .015, .019), '#6b4226'); s.asta(a - d * .02 + n * .016, a + d * .72 + n * .016, .010, .008, '#3a3d42', 8, True); s.asta(a + d * .70 + n * .004, a + d * 1.05 + n * .004, .008, .001, '#8d9298', 6, True); s.asta(a - d * .02 + n * .02, a - d * .02 + n * .02 + u * .06, .006, .008, '#3a3d42', 6, True); return s.finisci()
def borghese(seme=5, cappotto='#2b3036', **k):
    s = Persona('borghese', dict(sesso='male', eta=.6, muscoli=.35, peso=.95, altezza=1.72, tratti={'head/head-fat': .8, 'head/head-round': .7, 'neck/neck-double': .8, 'nose/nose-volume': .6}), {'schiena': (-6, 0, 0), 'collo': (2, 0, 0), 'testa': (2, 0, -16)} | braccia(P((-.2, .5, -1), (.55, -.2, -.8), (.6, -.3, -.7), .6), P((.1, -.42, -1), (.6, -.12, -.6), (.5, 0, -.9), .8)) | gambe((.02, .14, -1), (-.02, .05, -1), (.12, -.16, -1), (0, -.05, -1), .5, .5), seme)
    s.stivali('#17161a', alti=.16); s.calzoni('#50504f', fine=.07); s.colletto('#d8d0c0', .055, .2, largo=.002, risvolto=False); s.cappotto(cappotto, fine=.42, agio=.024, ampia=.10, doppio=True, bottoni='#8f7a4a', orli=.5, collo=0); s.colletto('#5a3b26', .06, 0, pelo='#5a3b26', largo=.022); s.volto(pelle='#c49a88', capelli='#6b5f55', rosso=.8, barba=.35, baffi=.8, guanti='#c8a64a', **k); s.copricapo('bombetta', '#1c1c20')
    import numpy as np; a = s.palmo('R'); s.asta(a + [-.01, 0, .06], [a[0] + .10, a[1] - .02, 0], .010, .007, '#4a2d1c', 8, True); s.palla(a + [-.012, 0, .07], .020, '#d9c27a'); return s.finisci()
def marinaio(seme=6, giacca='#1f3350', **k):
    s = Persona('marinaio', dict(sesso='male', eta=.25, muscoli=.8, peso=.35, altezza=1.80, tratti={'head/head-rectangular': .5, 'chin/chin-prominent': .6, 'cheek/*-cheek-bones': .5, 'nose/nose-width2': .5}), {'schiena': (-4, -4, -6), 'collo': (0, 0, 0), 'testa': (-4, 6, 20)} | braccia(P((-.25, .7, -.8), (.45, -.75, -.35), (.2, -1, -.4), .9), P((-.05, -.35, -1), (.12, -.1, -1), (.2, 0, -1), .4)) | gambe((.05, .24, -1), (-.02, .10, -1), (-.02, -.14, -1), (-.06, -.03, -1), .6, .3), seme)
    s.stivali('#1a1818', alti=.18); s.calzoni('#22242b', fine=.07, campana=.5, agio=.016); s.colletto('#c9c6ba', .02, .2, largo=.002, risvolto=False); s.cappotto(giacca, fine=.80, agio=.022, ampia=.05, doppio=True, bottoni='#d2b35a', orli=.55); s.volto(pelle='#b88a72', capelli='#2a211c', rosso=.5, rasatura=.6, **k); s.copricapo('marinaio', '#1f2430', fascia='#14161c')
    import numpy as np; v0 = s.c.g('spine02'); A, t = s.c.G['spine02']; s.asta(A @ (v0 + [.165, .13, .10]) + t, A @ (v0 + [.17, -.13, -.17]) + t, .02, .02, '#6a4a2c', 8, piatta=.35)
    for i in range(7): q = v0 + np.array([.178, .13, .10]) * (1 - i / 6) + np.array([.183, -.13, -.17]) * (i / 6); s.palla(A @ (q - v0 * 0) + t, .010, '#b5923f')
    return s.finisci()
def passo(f=1, braccio=True):
    """Camminata; f = 1 o -1: quale gamba è avanti."""
    a, d = ('L', 'R') if f > 0 else ('R', 'L'); q = {'L': 1, 'R': -1}; p = {'schiena': (9, 0, 6 * f), f'coscia.{a}': (.42, .05 * q[a], -1), f'gamba.{a}': (.22, .02 * q[a], -1), f'piede.{a}': (1, .15 * q[a], -.15), f'coscia.{d}': (-.16, .05 * q[d], -1), f'gamba.{d}': (-.62, .02 * q[d], -1), f'piede.{d}': (.75, .12 * q[d], -.95)}
    if braccio: p |= {f'braccio.{d}': (.35, .22 * q[d], -1), f'avambraccio.{d}': (.75, 0, -.8), f'mano.{d}': (.8, 0, -.7), f'braccio.{a}': (-.35, .25 * q[a], -1), f'avambraccio.{a}': (.05, .05 * q[a], -1), f'mano.{a}': (.1, 0, -1)}
    return p
_su = lambda q, x=.35: (x, .30 * q, 1)
POSE = {   # pose pronte; 'base' è quella della ricetta
    'base': {}, 'cammina': passo(1), 'cammina2': passo(-1), 'cammina_ferme': passo(1, False), 'cammina2_ferme': passo(-1, False),
    'infreddolito': {'schiena': (14, 0, 0), 'testa': (-10, 0, 14)} | braccia(P((.12, .32, -1), (.62, -.62, -.10), (.5, -.9, .1), .6), P((.2, -.3, -1), (.62, .62, -.02), (.5, .9, 0), .6)),
    'grida': passo(1, False) | {'schiena': (-2, 0, -8), 'testa': (-18, 0, 0)} | braccia(P((.3, .45, -.9), (.9, .1, .15), (1, 0, .2), .7), P((.30, -.45, .8), (.2, -.02, 1), (.1, 0, 1), 1)),
    'regge': passo(-1, False) | {'testa': (-10, 0, 0)} | braccia(P((.75, .15, .15), (.35, -.25, 1), (.1, -.2, 1), .9), P((.75, -.15, .35), (.25, .22, 1), (.1, .2, 1), .9))}
def crea(nome, posa=None, **k):
    POSA.clear(); POSA.update(POSE[posa] if isinstance(posa, str) else posa or {}); o = TUTTI[nome](**k); POSA.clear(); return o
TUTTI = dict(operaio=operaio, operaia=operaia, anziana=anziana, soldato=soldato, borghese=borghese, marinaio=marinaio)
ELENCO = [('operaio', 'base', {}), ('operaio', 'infreddolito', dict(giacca='#3c4450', seme=11)), ('operaio', 'cammina', dict(giacca='#4a4032', seme=12)), ('operaio', 'cammina2', dict(giacca='#5b3524', seme=13)), ('operaio', 'grida', dict(giacca='#38434a', seme=14)), ('operaio', 'regge', dict(giacca='#6a4a30', seme=15)),
    ('operaia', 'base', {}), ('operaia', 'infreddolito', dict(giacca='#5a3a34', fazzoletto='#b9b2a2', seme=21)), ('operaia', 'cammina', dict(giacca='#3a4254', fazzoletto='#a9762f', seme=22)), ('operaia', 'cammina2', dict(giacca='#4b4a3a', fazzoletto='#c8c0ac', seme=23)), ('operaia', 'grida', dict(giacca='#6b4630', fazzoletto='#5d7a80', seme=24)), ('operaia', 'regge', dict(giacca='#35504e', fazzoletto='#c9b48a', seme=25)),
    ('anziana', 'base', {}), ('anziana', 'cammina_ferme', dict(scialle='#5d5f63', seme=31)), ('soldato', 'base', {}), ('soldato', 'cammina_ferme', dict(seme=41)), ('marinaio', 'base', {}), ('marinaio', 'cammina2', dict(seme=61)), ('borghese', 'base', {}), ('borghese', 'cammina_ferme', dict(cappotto='#4a4038', seme=51))]
