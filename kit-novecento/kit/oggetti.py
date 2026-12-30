"""Oggetti di strada, mezzi, natura, effetti. Origine a terra, al centro; il davanti guarda +x."""
import math
from .base import Forma, scritta

def lampione(nome='lampione', alt=4.6, acceso=True, seme=0):
    F = Forma(nome, seme); F.cilindro(0, 0, 0, .24, .5, 'ferro', .17); F.cilindro(0, 0, .5, .09, alt - 1.2, 'ferro', .055); F.cilindro(0, 0, 1.3, .13, .12, 'ferro'); F.tubo((-.4, 0, alt - .85), (.4, 0, alt - .85), .03, 'ferro'); F.cilindro(0, 0, alt - .7, .13, .5, 'luce' if acceso else 'vetro', .24, 6, False); F.cilindro(0, 0, alt - .2, .3, .25, 'ferro', .05, 6, False); return F.oggetto()
def tram(nome='tram', seme=0, fermo=True):
    F = Forma(nome, seme, .006); F.scatola(0, 0, .45, 8.6, 2.2, .22, 'ferro'); F.scatola(0, 0, .67, 6.3, 2.2, .95, 'carrozza_a'); F.scatola(0, 0, 1.6, 6.4, 2.26, .1, 'ottone'); F.scatola(0, 0, 1.2, 6.36, 2.24, .2, 'carrozza_b'); [F.scatola(0, q * 1.05, 2.8, 2.6, .07, .3, 'carta') for q in (-1, 1)]; [F.scatola(0, q * 1.1, 2.89, 2.1, .02, .12, 'inchiostro') for q in (-1, 1)]
    F.scatola(0, 0, 1.7, 6.1, 1.95, .95, 'vetro')
    for i in range(8): [F.scatola(-3.05 + i * 6.1 / 7, s * 1.02, 1.7, .14, .13, .95, 'carrozza_b') for s in (-1, 1)]
    F.scatola(0, 0, 2.62, 8.7, 2.4, .16, 'carrozza_b'); F.scatola(0, 0, 2.78, 5.6, 1.4, .34, 'carrozza_b'); F.scatola(0, 0, 3.12, 5.9, 1.65, .1, 'tetto')
    for s in (-1, 1):
        F.scatola(s * 3.72, 0, .67, 1.12, 2.06, .95, 'carrozza_a'); F.scatola(s * 3.72, 0, 1.6, 1.16, 2.1, .1, 'ottone'); F.scatola(s * 3.72, 0, 1.7, 1.05, 1.9, .95, 'vetro'); [F.scatola(s * a, q, 1.7, .12, .12, .95, 'carrozza_b') for a, q in ((4.22, -.97), (4.22, 0), (4.22, .97))]; F.scatola(s * 3.72, 0, 1.2, 1.15, 2.09, .2, 'carrozza_b'); F.scatola(s * 3.9, 0, 2.8, .1, 1.7, .32, 'carta'); F.scatola(s * 3.9 + s * .06, 0, 2.89, .02, 1.3, .13, 'inchiostro'); F.cilindro(s * 4.32, 0, 1.1, .16, .1, 'luce'); F.scatola(s * 3.12, 0, .67, .1, 2.0, 1.95, 'carrozza_b'); F.scatola(s * 3.7, 1.15, .25, .8, .3, .08, 'legno')
        for k in (-1, 1):
            with F.spinta(s * 1.5, k * .8, .42, rx=math.pi / 2): F.cilindro(0, 0, -.06, .42, .12, 'ferro', n=14)
    F.tubo((.3, 0, 3.2), (-2.4, 0, 5.0), .04, 'ferro'); F.tubo((-2.4, -.5, 5.0), (-2.4, .5, 5.0), .04, 'ferro'); return F.oggetto()
def carro(nome='carro', carico='casse', slitta=False, seme=0):
    F = Forma(nome, seme, .015); F.scatola(0, 0, .75, 2.8, 1.5, .1, 'legno'); [F.scatola(0, s * .74, .85, 2.8, .06, .42, 'legno_chiaro') for s in (-1, 1)]; F.scatola(-1.4, 0, .85, .06, 1.5, .42, 'legno_chiaro')
    [F.tubo((1.4, s * .5, .75), (3.7, s * .36, .95), .045, 'legno') for s in (-1, 1)]
    for s in (-1, 1):
        if slitta: F.scatola(0, s * .6, .05, 3.0, .1, .12, 'ferro'); F.tubo((1.5, s * .6, .1), (1.95, s * .6, .6), .05, 'ferro'); [F.scatola(x, s * .6, .15, .1, .1, .62, 'legno') for x in (-1, 0, 1)]; continue
        for x, r in ((-.85, .6), (.95, .48)):
            with F.spinta(x, s * .88, r, rx=math.pi / 2):
                for i in range(14): a, b = 6.2832 * i / 14, 6.2832 * (i + 1) / 14; F.tubo((r * math.cos(a), r * math.sin(a), 0), (r * math.cos(b), r * math.sin(b), 0), .05, 'legno', n=5)
                [F.tubo((0, 0, 0), (r * math.cos(i * 1.047), r * math.sin(i * 1.047), 0), .03, 'legno', n=4) for i in range(6)]
    if carico == 'casse': [F.scatola(-.9 + i * .72, -.32 + j * .66, .86, .62, .58, .5 + .3 * ((i + j) % 2), 'legno_chiaro', F.rnd.uniform(-.1, .1)) for i in range(3) for j in range(2)]
    elif carico == 'sacchi': [F.palla(-1 + i * .5, -.35 + j * .7, 1.08 + k * .3, .36, 'scialle_a', 1, .8, .55, ruvida=.08) for k in range(2) for i in range(4 - k) for j in range(2)]
    elif carico == 'legna': [F.tubo((-1.3, -.6 + i * .2, .95 + k * .18), (1.3, -.6 + i * .2, .95 + k * .18), .09, 'corteccia') for k in range(3) for i in range(7 - k)]
    return F.oggetto()
def cavallo(nome='cavallo', manto='manto', cavaliere=False, passo=.3, seme=0):
    F = Forma(nome, seme); c = lambda p, r, m=manto, n=9: F.corda(p, r, m, n)
    c([(-.92, 0, 1.3), (-.68, 0, 1.36), (-.2, 0, 1.24), (.3, 0, 1.25), (.68, 0, 1.3)], [(.17, .2), (.29, .33), (.3, .31), (.28, .34), (.18, .24)], n=12)
    c([(.5, 0, 1.36), (.86, 0, 1.68), (1.06, 0, 2.02)], [(.17, .32), (.12, .22), (.09, .15)]); c([(1.0, 0, 2.08), (1.24, 0, 1.96), (1.5, 0, 1.7)], [(.1, .15), (.085, .12), (.055, .075)])
    c([(.62, 0, 1.72), (.86, 0, 1.98), (1.04, 0, 2.2)], [(.035, .07)] * 3, 'inchiostro', 6); [F.tubo((1.02, s * .06, 2.17), (1.05, s * .085, 2.36), .035, manto, .008, 4) for s in (-1, 1)]; c([(-.92, 0, 1.45), (-1.12, 0, 1.2), (-1.1, 0, .6)], [.06, .1, .035], 'inchiostro', 6)
    for x, s, a, dietro in ((.55, -1, passo, 0), (.55, 1, -passo, 0), (-.68, -1, -passo, 1), (-.68, 1, passo, 1)):
        y = s * .15; g = (x + a * .55 + (.08 if dietro else .03), y, .66); n_ = (x + a * .9 - (.12 if dietro else .02), y, .3 + max(0, a) * .1); z = (x + a * .95 - (.02 if dietro else 0), y, .08 + max(0, a) * .12); c([(x, y * .9, 1.2), (x + a * .25 + (.05 if dietro else 0), y, .95), g, n_, z], [(.12, .2), (.095, .14), .06, .045, .05]); F.cilindro(z[0] + .03, y, z[2] - .08, .075, .09, 'inchiostro', .06)
    [F.tubo((1.42, s * .07, 1.76), (.35, s * .12, 1.72), .012, 'cuoio', n=4) for s in (-1, 1)]; F.tubo((1.3, -.09, 1.86), (1.3, .09, 1.86), .02, 'cuoio')
    if cavaliere:
        from .figure import corpo_in
        F.scatola(-.05, 0, 1.52, .72, .5, .09, 'cuoio'); F.scatola(-.12, 0, 1.3, .7, .64, .24, 'stoffa_c', punta=.85)
        with F.spinta(-.05, 0, .76): corpo_in(F, cavaliere, 'in_sella')
    return F.oggetto(neve=0, usura=0)
def barricata(nome='barricata', lung=9, alt=1.7, seme=0):
    """Cresce con alt: da 0,6 (iniziata) a 2,2 (completa)."""
    F = Forma(nome, seme, .02); R = F.rnd
    for _ in range(int(lung * alt * 5)):
        x, z = R.uniform(-lung / 2, lung / 2), R.random() ** 1.6 * alt * .8; t = R.random()
        with F.spinta(x, R.gauss(0, .4) * (1.4 - z / alt), z, R.uniform(-.5, .5), R.uniform(-.4, .4), R.uniform(-.4, .4)):
            if t < .3: a = R.uniform(.5, .9); F.scatola(0, 0, 0, a * 1.3, a, a * .8, 'legno_chiaro'); F.scatola(0, 0, a * .35, a * 1.34, a * 1.04, .08, 'legno')
            elif t < .5: F.palla(0, 0, .25, .42, 'scialle_a', 1.2, .8, .5)
            elif t < .8: F.scatola(0, 0, 0, R.uniform(1.4, 2.8), .2, .07, 'legno')
            elif t < .9: F.cilindro(0, 0, 0, .32, .85, 'legno'); [F.cilindro(0, 0, q, .335, .05, 'ferro') for q in (.12, .65)]
            else: F.scatola(0, 0, 0, .6, .5, .08, 'legno_chiaro'); [F.scatola(u * .25, w * .2, -.5, .06, .06, .5, 'legno') for u in (-1, 1) for w in (-1, 1)]
    return F.oggetto()
def colonna_manifesti(nome='colonna_manifesti', seme=0):
    F = Forma(nome, seme); F.cilindro(0, 0, 0, .75, .4, 'pietra', n=16); F.cilindro(0, 0, .4, .62, 2.5, 'intonaco_b', n=16); F.cilindro(0, 0, 2.9, .82, .16, 'ferro', n=16); F.cilindro(0, 0, 3.06, .72, .6, 'tetto', .1, 16)
    for i in range(9): a = i * .78 + F.rnd.uniform(-.1, .1); z = .6 + F.rnd.random() * 1.2; F.scatola(.63 * math.cos(a), .63 * math.sin(a), z, .02, .42, F.rnd.uniform(.5, .8), F.rnd.choice(['carta', 'carta', 'scialle_a', 'scialle_c', 'intonaco_a']), a)
    return F.oggetto(neve=None)
def albero(nome='albero', alt=7, foglie=0.0, seme=0):
    F = Forma(nome, seme); R = F.rnd
    def ramo(p, d, l, r, k):
        q = [p[i] + d[i] * l for i in range(3)]; F.tubo(p, q, r, 'corteccia', r * .66, 5)
        if k: [ramo(q, [d[0] * .75 + R.uniform(-.55, .55), d[1] * .75 + R.uniform(-.55, .55), d[2] * .8 + R.uniform(0, .3)], l * R.uniform(.6, .82), r * .62, k - 1) for _ in range(3 if k > 2 else 2)]
        if k <= 1 and R.random() < foglie: F.palla(*q, alt * .075 * R.uniform(.7, 1.3), 'foglia', n=7, k=5, ruvida=.25)
    ramo((0, 0, 0), (R.uniform(-.06, .06), 0, 1), alt * .32, alt * .024, 5); return F.oggetto()
def binari(nome='binari', lung=20, traversine=True, tolti=0.0, seme=0):
    """tolti 0-1: quanta parte è stata smontata, dal fondo."""
    F = Forma(nome, seme); L = lung * (1 - tolti)
    [F.scatola(L / 2, s * .72, .02, L, .09, .12, 'ferro') for s in (-1, 1)]
    if traversine: [F.scatola(.4 + i * .8, F.rnd.uniform(-.05, .05), -.06, .24, 2.3, .12, 'legno', F.rnd.uniform(-.05, .05) if i * .8 < L else F.rnd.uniform(-.6, .6)) for i in range(int(lung / .8))]
    if tolti: [F.scatola(L + 2 + i, 1.9 + i * .4, .02, 5, .09, .12, 'ferro', .3 + i * .25) for i in range(3)]
    return F.oggetto()
def cumulo(nome='cumulo', lung=6, larg=1.6, alt=.7, mat='neve', seme=0):
    F = Forma(nome, seme, .05); R = F.rnd; nx, ny = max(8, int(lung * 5)), 14; g = [(R.uniform(-.42, .42), R.uniform(-.2, .2), R.uniform(.12, .22), R.uniform(.5, 1)) for _ in range(int(lung * 1.6) + 3)]
    def quota(u, w): return max(0, max(k * (1 - ((u - a) * lung / larg / .62) ** 2 - ((w - b) / .42) ** 2) for a, b, c, k in g)) ** .7 * alt - .04
    V = [((i / nx - .5) * lung, (j / ny - .5) * larg, quota(i / nx - .5, j / ny - .5)) for i in range(nx + 1) for j in range(ny + 1)]; F.grezzo(V, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], mat, True); return F.oggetto()
def braciere(nome='braciere', acceso=True, seme=0):
    F = Forma(nome, seme); F.cilindro(0, 0, .12, .3, .62, 'ferro', .36, 12); [F.cilindro(0, 0, z, .37, .05, 'ferro', n=12) for z in (.2, .66)]
    for i in range(7): a = i * .9; F.tubo((.2 * math.cos(a), .2 * math.sin(a), .6), (-.12 * math.cos(a), .1 * math.sin(a), 1.0), .035, 'corteccia', n=5)
    if acceso: [F.corda([(.15 * math.cos(q), .15 * math.sin(q), .68), (.13 * math.cos(q + .5), .13 * math.sin(q + .5), .68 + h * .4), (.06 * math.cos(q + 1.3), .06 * math.sin(q + 1.3), .68 + h * .75), (.05 * math.cos(q + 2.2), .05 * math.sin(q + 2.2), .68 + h)], [.085, .075, .04, .004], 'luce', 7) for q, h in ((.3, .5), (1.5, .34), (2.6, .62), (3.7, .40), (4.9, .55), (5.7, .30))]
    return F.oggetto(neve=0)
def cavi(nome='cavi', punti=((0, 0, 6), (20, 0, 6)), freccia=.5, r=.018):
    F = Forma(nome)
    for a, b in zip(punti, punti[1:]):
        q = [tuple(a[j] + (b[j] - a[j]) * i / 10 - (freccia * 4 * (i / 10) * (1 - i / 10) if j == 2 else 0) for j in range(3)) for i in range(11)]; [F.tubo(u, w, r, 'ferro', n=4) for u, w in zip(q, q[1:])]
    return F.oggetto(neve=0)
def bandiera(nome='bandiera', drappo='rosso', alta=3.4, larg=1.3, alt=.8, seme=0):
    """Asta dritta da mettere in mano a chi 'regge'."""
    F = Forma(nome, seme); F.tubo((0, 0, .9), (.05, 0, alta), .02, 'legno', n=6); V = []; n = 9
    for i in range(n + 1): u = i / n; y = .13 * math.sin(u * 7 + seme) * (.3 + u); V += [(.04 - u * larg, y, alta - alt - .05 - u * u * .25), (.05 - u * larg, y + .04, alta - .05 - u * u * .18)]
    F.grezzo(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], drappo, True); return F.oggetto(neve=0)
def striscione(nome='striscione', testo='', larg=4.2, alt=.95, quota=2.9, colore='rosso', inchiostro='carta', portatori=(), seme=0):
    """Portato da due figure, una per estremo. Il testo guarda -y."""
    F = Forma(nome, seme); n = 12; V = []
    for i in range(n + 1): x = -larg / 2 + larg * i / n; y = .13 * math.sin(i * 1.1 + seme); s = -.32 * math.sin(math.pi * i / n); V += [(x, y, quota + s), (x, y, quota + alt + s)]
    F.grezzo(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], colore); [F.tubo((s * larg / 2, 0, .9), (s * larg / 2, 0, quota + alt + .1), .03, 'legno', n=5) for s in (-1, 1)]; o = F.oggetto(neve=0)
    if portatori:
        from .figure import corpo_in
        G = Forma(nome + '_portatori', seme)
        for s, chi in zip((-1, 1), portatori):
            with G.spinta(s * larg / 2 - .3, .18, 0): corpo_in(G, chi, 'regge')
        q = G.oggetto(neve=0, usura=0); q['persona'] = 1; q.parent = o
    if testo: scritta(testo, alt * .56, inchiostro, 0, -.17, quota + alt / 2 - .29, 0, o)
    return o
def fumo(nome='fumo', alt=16, r=1.1, vento=(.8, .5), densita=.75, seme=0):
    """Sbuffi che salgono e si aprono. Serve per camini, incendi, vapore, artiglieria."""
    import bpy
    from .base import STATO, lin, tema
    F = Forma(nome, seme); R = F.rnd; n = 26
    for i in range(n): t = i / n; F.palla(vento[0] * alt * t ** 1.4 + R.gauss(0, r * t), vento[1] * alt * t ** 1.4 + R.gauss(0, r * t), alt * t * .8, r * (.55 + 2.1 * t) * R.uniform(.8, 1.15), 'fumo', n=16, k=10)
    o = F.oggetto(neve=0, usura=0); m = bpy.data.materials.new('fumo_velo'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; P = N['Principled BSDF']; P.inputs['Base Color'].default_value = lin(tema(STATO['tema'])['fumo'][0]); P.inputs['Roughness'].default_value = 1
    w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = .15; q.inputs[2].default_value = .85; q.inputs[3].default_value = densita * .55; q.inputs[4].default_value = 0; L.new(w.outputs[1], q.inputs[0]); L.new(q.outputs[0], P.inputs['Alpha']); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = False; return o
def discesa(nome='discesa', alt=3.6, larg=6.0, pedata=.5, alzata=.2, seme=0):
    """Scalinata di pietra dalla banchina al fiume. Origine in cima, al centro; scende verso +x."""
    F = Forma(nome, seme, .008); n = round(alt / alzata); [F.scatola((i + .5) * pedata, 0, -alt - .4, pedata + .01, larg, alt + .4 - i * alzata, 'pietra') for i in range(n)]
    for s in (-1, 1): [F.scatola((i + .5) * pedata * 3, s * (larg / 2 + .3), -alt - .4, pedata * 3 + .01, .6, alt + .95 - i * alzata * 3, 'pietra#blocchi') for i in range(math.ceil(n / 3))]
    return F.oggetto()
def ghiaccio_tagliato(nome='ghiaccio_tagliato', lung=7, file=3, alt=3, seme=0):
    """Blocchi segati dal fiume e accatastati."""
    F = Forma(nome, seme, .02); R = F.rnd; n = int(lung / 1.1)
    for k in range(alt):
        for i in range(n - k):
            for j in range(file):
                if k == alt - 1 and R.random() < .3: continue
                F.scatola((i - (n - k - 1) / 2) * 1.12 + R.uniform(-.05, .05), (j - (file - 1) / 2) * .78 + R.uniform(-.04, .04), k * .6, 1.04, .7, .58, 'ghiaccio_vivo', R.uniform(-.05, .05))
    for _ in range(5): F.scatola(R.uniform(-lung / 2, lung / 2), R.choice((-1, 1)) * (file * .39 + R.uniform(.5, 1.1)), -.05, 1, .7, .5, 'ghiaccio_vivo', R.uniform(0, 3))
    return F.oggetto(neve=.75)
