"""Figure componibili: ruolo (abiti) x posa (gesto) x oggetto in mano. Il davanti guarda +x. Colori sostituibili uno per uno."""
import math
from .base import Forma

RUOLI = {   # orlo: quota del cappotto; largo: ampiezza dell'orlo
    'operaia':  dict(orlo=.14, largo=.29, busto='stoffa_b', gonna='stoffa_a', testa='fazzoletto', capo='scialle_a', giacca=.52, scala=.94),
    'anziana':  dict(orlo=.12, largo=.33, busto='stoffa_a', gonna='stoffa_a', testa='scialle', capo='scialle_c', scala=.9),
    'operaio':  dict(orlo=.62, largo=.25, busto='stoffa_a', gambe='stoffa_b', testa='berretto', capo='stoffa_b', scala=1),
    'soldato':  dict(orlo=.36, largo=.28, busto='divisa', gambe='divisa', testa='colbacco', capo='astrakan', cinghia=True, cappuccio='scialle_a', scala=1.02),
    'marinaio': dict(orlo=.72, largo=.22, busto='stoffa_c', gambe='inchiostro', testa='piatto', capo='inchiostro', cinghia=True, scala=1),
    'borghese': dict(orlo=.42, largo=.26, busto='inchiostro', gambe='inchiostro', testa='bombetta', capo='inchiostro', scala=1),
    'bambino':  dict(orlo=.5, largo=.27, busto='stoffa_d', gambe='stoffa_a', testa='berretto', capo='stoffa_b', scala=.68),
}
#            gambe (avanti, avanti)  braccia: (avanti, fuori, gomito) sinistra e destra, inclinazione del busto
POSE = {
    'fermo':     ((0, 0), ((.1, .1, .3), (.1, .1, .3)), 0), 'infreddolito': ((.03, -.03), ((.55, .05, 1.7), (.55, .05, 1.7)), .07),
    'cammina':   ((.42, -.42), ((-.45, .1, .35), (.45, .1, .5)), .05), 'corre': ((.75, -.8), ((-.9, .15, 1.4), (.9, .15, 1.5)), .22),
    'grida':     ((.15, -.15), ((.3, .15, .5), (2.7, .3, .25)), .03), 'braccia_alte': ((.1, -.1), ((2.7, .35, .2), (2.7, .35, .2)), -.03),
    'porta':     ((.35, -.35), ((1.1, 0, 1.0), (1.3, 0, .9)), .02), 'guardia': ((.08, -.08), ((.75, -.25, 1.3), (.35, .05, 1.5)), 0),
    'regge':     ((.2, -.2), ((1.75, .1, .5), (1.75, .1, .5)), 0), 'parla': ((.05, -.05), ((.9, .3, .9), (1.25, .1, .5)), .06),
    'lavora':    ((.25, -.2), ((1.1, 0, .4), (1.1, 0, .4)), .4), 'in_sella': ((1.1, 1.1), ((.6, .1, .9), (.6, .1, .9)), 0),
}
def corpo_in(F, ruolo='operaio', posa='fermo', mano=None, **cambia):
    r = {**RUOLI[ruolo], **cambia}; (g1, g2), br, inc = POSE[posa]; k = r['scala'] * 1.08; b = r['busto']; ga = r.get('gambe', r.get('gonna', 'stoffa_a')); s0 = lambda z: inc * max(0, z - .8)
    with F.spinta(sc=k):
        for s, a in ((-1, g1), (1, g2)):
            gi = (.44 * math.sin(a) + .03, s * .1, .9 - .44 * math.cos(a)); q = a - (.35 if a < 0 else 0); pi = (gi[0] - .03 + .42 * math.sin(q), s * .1, max(.08, gi[2] - .42 * math.cos(q)))
            if posa == 'in_sella': gi = (.33, s * .31, .72); pi = (.2, s * .35, .26)
            st = 'cuoio' if r.get('cinghia') else ga; F.corda([(0, s * .09, .95), gi, tuple((x + y) / 2 for x, y in zip(gi, pi))], [.115, .09, .078], ga); F.corda([tuple(x * .7 + y * .3 for x, y in zip(gi, pi)), pi], [.085, .062], st); F.corda([(pi[0] - .04, pi[1], pi[2] - .03), (pi[0] + .08, pi[1], pi[2] - .04), (pi[0] + .2, pi[1], pi[2] - .055)], [(.055, .05), (.055, .045), (.045, .03)], 'cuoio', 7)
        o = max(r['orlo'], .62 if posa == 'in_sella' else 0); w = r['largo'] * (1 + .3 * abs(g1 - g2)); av = .05 * (g1 + g2); gn = r.get('gonna', b); n = 14
        def panno(anelli, m, pieghe=0.0):                      # stoffa con pieghe che si aprono verso l'orlo
            V = []; z0, z1 = anelli[0][0], anelli[-1][0]
            for z, rx, ry in anelli:
                f = pieghe * (z1 - z) / max(.01, z1 - z0)
                for i in range(n): t = 6.2832 * i / n; e = 1 + f * math.cos(i * math.pi) + f * .5 * math.sin(3 * t + 1); V.append((s0(z) + rx * e * math.cos(t), ry * e * math.sin(t), z))
            F.grezzo(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(anelli) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(anelli) - 1) * n, len(anelli) * n))], m, True)
        panno([(o, w, w * .9), (o + (.94 - o) * .3, w * .93, w * .85), (o + (.94 - o) * .7, w * .74, w * .74), (.97, .165, .19)], gn, .09)
        panno([(.86, .2, .225), (.98, .168, .198), (1.15, .18, .215), (1.32, .178, .228), (1.42, .15, .222), (1.48, .105, .16), (1.53, .06, .07)], b)
        if r.get('giacca'): panno([(r['giacca'], .262, .262), (.74, .222, .24), (.97, .176, .204)], b, .06)      # cappotto corto sopra la gonna
        if r['testa'] != 'scialle': F.corda([(s0(1.45) + .1, .1, 1.45), (s0(1.3) + .185, .0, 1.3), (s0(1.0) + .18, -.02, .99)], [.016] * 3, 'inchiostro', 5)                       # abbottonatura
        if r.get('grembiule'):
            G = [(s0(z) + (rx + .035) * math.cos(q), (ry + .035) * math.sin(q), z) for z, rx, ry in ((o + .14, w * 1.03, w * .95), (o + (.94 - o) * .35, w * .97, w * .89), (o + (.94 - o) * .7, w * .8, w * .8), (.99, .165, .19)) for q in (-.75, -.38, 0, .38, .75)]; F.grezzo(G, [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(3) for i in range(4)], r['grembiule'], True)
        if r.get('cinghia'): panno([(.965, .186, .214), (1.03, .186, .214)], 'cuoio'); F.corda([(s0(1.0) + .19, -.1, 1.02), (s0(1.25) + .195, .03, 1.25), (s0(1.46) + .05, .17, 1.47), (s0(1.25) - .19, .02, 1.25), (s0(1.0) - .19, -.1, 1.02)], [(.022, .012)] * 5, 'cuoio', 5); F.scatola(s0(1) + .19, 0, .965, .02, .06, .065, 'ottone')
        mani = []
        for s, (av, fu, go) in zip((1, -1), br):
            sp = (s0(1.4), s * .2, 1.4); d = lambda a, f: (math.sin(a) * math.cos(f), s * math.sin(f), -math.cos(a) * math.cos(f)); e = d(av, fu); g = tuple(sp[i] + .3 * e[i] + (s * .035 if i == 1 else 0) for i in range(3)); e2 = d(av + go, fu * .4); h = tuple(g[i] + .27 * e2[i] for i in range(3)); F.corda([sp, tuple((x + y) / 2 + (s * .02 if i == 1 else 0) for i, (x, y) in enumerate(zip(sp, g))), g, tuple(x * .25 + y * .75 for x, y in zip(g, h))], [.088, .076, .068, .062], b); F.palla(h[0], h[1], h[2], .05, r.get('guanti', 'pelle'), 1.1, .8, 1.1, n=7, k=5); mani.append(h)
        x, z = s0(1.63) + .025, 1.635; p_ = 'pelle'; F.corda([(s0(1.48), 0, 1.47), (x - .02, 0, 1.58)], [.055, .052], p_, 7); F.corda([(x - .01, 0, z - .1), (x + .01, 0, z - .03), (x, 0, z + .06), (x - .01, 0, z + .1)], [(.055, .06), (.083, .095), (.09, .105), (.06, .07)], p_, 9); F.palla(x + .1, 0, z - .015, .02, p_, 1.2, .7, 1.3, n=5, k=4); [F.palla(x + .088, q * .034, z + .02, .011, 'inchiostro', n=5, k=3) for q in (-1, 1)]; c = r['capo']; t = r['testa']
        if r.get('barba'): F.palla(x + .045, 0, z - .075, .066, r['barba'], .9, 1, 1.15, n=7, k=5)
        elif r.get('baffi'): F.scatola(x + .1, 0, z - .05, .025, .085, .02, r['baffi'])
        if t not in ('scialle', 'fazzoletto'): F.palla(x - .03, 0, z + .01, .096, 'barba', .95, .95, 1.05, n=8, k=5)
        if r.get('cappuccio'): F.corda([(x + .09, .06, 1.5), (x + .02, .115, 1.52), (x - .1, .05, 1.53), (x - .1, -.05, 1.53), (x + .02, -.115, 1.52), (x + .09, -.06, 1.5)], [.035] * 6, r['cappuccio'], 6); [F.corda([(x + .09, s * .05, 1.5), (s0(1.3) + .19, s * .08, 1.32), (s0(1.12) + .195, s * .09, 1.08)], [(.03, .012)] * 3, r['cappuccio'], 5) for s in (-1, 1)]
        if t == 'scialle':
            F.corda([(x + .012, 0, z + .115), (x - .055, 0, z + .06), (x - .07, 0, z - .06), (x - .05, 0, 1.47)], [(.075, .055), (.112, .105), (.11, .1), (.13, .12)], c, 10); F.corda([(x + .05, .08, z + .06), (x + .06, .085, z - .06), (x + .06, 0, z - .125), (x + .06, -.085, z - .06), (x + .05, -.08, z + .06)], [(.026, .03)] * 5, c, 6)
            panno([(1.24, .205, .262), (1.36, .2, .258), (1.46, .15, .2), (1.54, .085, .095)], c, .04); F.grezzo([(s0(1.3) - .2, .23, 1.3), (s0(1.3) - .2, -.23, 1.3), (s0(1.0) - .22, 0, .93), (s0(1.4) - .17, 0, 1.42)], [(0, 2, 3), (2, 1, 3), (0, 1, 2)], c)
        elif t == 'fazzoletto':
            F.corda([(x + .012, 0, z + .112), (x - .05, 0, z + .06), (x - .062, 0, z - .04), (x - .045, 0, z - .13)], [(.072, .052), (.108, .1), (.104, .094), (.075, .07)], c, 10); F.corda([(x + .05, .078, z + .06), (x + .058, .08, z - .05), (x + .05, 0, z - .115), (x + .058, -.08, z - .05), (x + .05, -.078, z + .06)], [(.022, .026)] * 5, c, 6)
            F.palla(x + .07, 0, z - .135, .028, c, n=6, k=4); [F.corda([(x + .07, 0, z - .14), (x + .1, q * .035, z - .2), (x + .115, q * .05, z - .25)], [(.02, .01)] * 3, c, 5) for q in (-1, 1)]; F.grezzo([(x - .1, .085, z - .06), (x - .1, -.085, z - .06), (s0(1.38) - .175, 0, 1.33)], [(0, 1, 2), (2, 1, 0)], c)
        elif t in ('berretto', 'visiera'): F.cilindro(x - .015, 0, z + .055, .104, .05, c, .11, 12); F.profilo([(z + .1, .11, .11, x - .015, 0), (z + .125, .155, .15, x - .01, 0), (z + .15, .13, .125, x - .02, 0), (z + .165, .05, .05, x - .02, 0)], c, 12); F.scatola(x + .115, 0, z + .055, .085, .13, .014, 'cuoio', punta=.98)
        elif t == 'colbacco': F.profilo([(z + .03, .118, .112, x - .012, 0), (z + .06, .135, .128, x - .012, 0), (z + .17, .132, .125, x - .015, 0), (z + .2, .1, .095, x - .02, 0), (z + .19, .04, .04, x - .02, 0)], c, 12); F.scatola(x + .124, 0, z + .1, .015, .03, .04, 'ottone')
        elif t == 'piatto': F.cilindro(x - .01, 0, z + .05, .106, .05, c, n=12); F.cilindro(x - .01, 0, z + .1, .15, .035, c, .14, 12); F.tubo((x - .11, .03, z + .07), (x - .19, .05, z - .12), .012, c, n=4)
        elif t == 'bombetta': F.cilindro(x, 0, z + .055, .165, .016, c, n=12); F.palla(x - .005, 0, z + .065, .112, c, n=10)
        elif t == 'elmetto': F.cilindro(x, 0, z + .04, .165, .025, c, .13, 12); F.palla(x, 0, z + .05, .125, c)
        h = mani[1]
        if mano == 'fucile': F.tubo((h[0] - .02, h[1], h[2] - .55), (h[0] + .02, h[1], h[2] + .15), .032, 'legno', n=5); F.tubo((h[0] + .02, h[1], h[2] + .1), (h[0] + .06, h[1], h[2] + .95), .017, 'ferro', .006, 5)
        elif mano == 'fucile_puntato': F.tubo((-.05, -.12, 1.2), (.5, -.05, 1.26), .032, 'legno', n=5); F.tubo((.45, -.05, 1.26), (1.25, .02, 1.34), .017, 'ferro', .006, 5)
        elif mano == 'cesto': F.cilindro(h[0], h[1] - .04, h[2] - .36, .12, .2, 'legno_chiaro', .17); F.tubo((h[0] - .12, h[1], h[2] - .2), h, .012, 'legno'); F.tubo((h[0] + .12, h[1], h[2] - .2), h, .012, 'legno')
        elif mano == 'pane': F.palla(h[0] + .05, h[1] + .08, h[2] + .04, .12, 'legno_chiaro', 1, 1.7, .7)
        elif mano == 'bandiera':
            F.tubo((h[0] - .05, h[1], h[2] - .75), (h[0] + .12, h[1], h[2] + 1.75), .022, 'legno', n=5); V = []; n = 7
            for i in range(n + 1): u = i / n; V += [(h[0] + .12 - u * 1.25, h[1] + .12 * math.sin(u * 7), h[2] + 1.0 - u * .15), (h[0] + .12 - u * 1.25, h[1] + .12 * math.sin(u * 7 + .4), h[2] + 1.72 - u * .1)]
            F.grezzo(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], r.get('drappo', 'rosso'), True)
def figura(nome='figura', ruolo='operaio', posa='fermo', mano=None, seme=0, **cambia):
    F = Forma(nome, seme); corpo_in(F, ruolo, posa, mano, **cambia); return F.oggetto(neve=0, usura=0)
