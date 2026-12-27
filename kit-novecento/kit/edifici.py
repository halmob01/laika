"""Edifici componibili. Il fronte guarda -y, la larghezza va lungo x, l'origine è lo spigolo sinistro del fronte a terra.
Le pareti sono fatte di celle (una per finestra): per questo lo stesso edificio può essere intatto, in rovina o in cantiere."""
import math
from .base import Forma, scritta

def cella(F, x, z, p, h, muro, tipo='finestra', luce=False, cornice='cornice', rotta=False, arco=False, frontone=False):
    t = .4; w, hw, s = {'finestra': (p * .42, h * .56, h * .24), 'grande': (p * .68, h * .68, h * .16), 'vetrina': (p * .74, h * .68, h * .1), 'porta': (p * .46, h * .76, 0), 'portone': (p * .66, h * .84, 0), 'cieca': (0, 0, 0)}[tipo]
    if not w: F.scatola(x + p / 2, t / 2, z, p, t, h, muro); return
    lato = (p - w) / 2; c = x + p / 2
    F.scatola(x + lato / 2, t / 2, z, lato, t, h, muro); F.scatola(x + p - lato / 2, t / 2, z, lato, t, h, muro); F.scatola(c, t / 2, z + s + hw, w, t, h - s - hw, muro)
    if s: F.scatola(c, t / 2, z, w, t, s, muro); F.scatola(c, -.06, z + s - .1, w + .3, .34, .1, cornice)
    if arco:
        n = 7; F.grezzo([(c - w / 2, -.02, z + s + hw)] + [(c - w / 2 * math.cos(math.pi * i / n), -.02, z + s + hw + w * .22 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(c + w / 2, -.02, z + s + hw)], [tuple(range(n + 3))[::-1]], 'vetro')
    else: F.scatola(c, -.05, z + s + hw, w + .34, .3, .17, cornice)
    if frontone and s: F.grezzo([(c - w / 2 - .25, -.2, z + s + hw + .17), (c + w / 2 + .25, -.2, z + s + hw + .17), (c, -.2, z + s + hw + .62), (c - w / 2 - .25, .02, z + s + hw + .17), (c + w / 2 + .25, .02, z + s + hw + .17), (c, .02, z + s + hw + .62)], [(0, 1, 2), (0, 2, 5, 3), (2, 1, 4, 5), (0, 3, 4, 1)], cornice)
    if tipo in ('porta', 'portone'):
        F.scatola(c, .22, z, w, .1, hw, 'legno'); F.scatola(c, .15, z, .06, .06, hw, 'ferro'); [F.scatola(c + k * w / 4, .15, z + hw * .15 + j * hw * .42, w * .3, .05, hw * .3, 'legno_chiaro') for k in (-1, 1) for j in (0, 1)]; return
    F.scatola(c, .3, z + s, w, .04, hw, 'luce' if luce else ('inchiostro' if rotta else 'vetro'))
    if rotta: return
    if tipo == 'finestra' and F.rnd.random() < .55: [F.scatola(c + k * w * .33, .27, z + s, w * .26, .02, hw, 'scialle_a') for k in (-1, 1)]
    te = 'legno' if tipo == 'vetrina' else 'cornice'
    for k in (-1, 1): F.scatola(c + k * (w / 2 - .04), .24, z + s, .09, .08, hw, te)
    nx, nz = (3, 3) if tipo == 'grande' else (1, 2)
    for i in range(1, nx + 1): F.scatola(c - w / 2 + w * i / (nx + 1), .24, z + s, .06, .07, hw, te)
    for i in range(nz + 1): F.scatola(c, .24, z + s + (hw - .07) * i / nz, w, .07, .07, te)

def edificio(nome='edificio', campate=5, piani=3, profondita=11, passo=3.0, alt=3.5, muro='intonaco_a', terra=None, finestra='finestra', tetto='falda', luci=.15, danni=0.0, cantiere=False, insegna=None, arco=False, lesene=False, comignoli=2, copertura='tetto', bugnato=False, frontoni=False, seme=0):
    """terra: elenco dei tipi di cella al piano terra. danni 0-1: quanta parte è crollata, dall'alto e da destra. cantiere: aggiunge i ponteggi."""
    F = Forma(nome, seme, .012); R = F.rnd; W = campate * passo; H = piani * alt; nl = max(1, round(profondita / passo)); pl = profondita / nl; terra = terra or ['porta'] + ['finestra'] * (campate - 1)
    def resta(u, k):                                           # u da 0 (sinistra) a 1 (destra), k piano
        return (k + .5) / piani < 1.25 - danni * 1.35 * (.35 + u) + R.uniform(-.12, .12) if danni else True
    vivi = {}
    for lato, (n, p, sp) in enumerate(((campate, passo, dict()), (nl, pl, dict(x=W, rz=math.pi / 2)), (campate, passo, dict(x=W, y=profondita, rz=math.pi)), (nl, pl, dict(y=profondita, rz=-math.pi / 2)))):
        with F.spinta(**sp):
            for i in range(n):
                su = True; u = {0: i / max(1, n - 1), 1: 1, 2: 1 - i / max(1, n - 1), 3: 0}[lato]
                for k in range(piani):
                    su = su and (k == 0 and danni < .95 or resta(u, k)); vivi[lato, i, k] = su
                    if not su:                                  # moncone frastagliato
                        q0 = alt * .75 if i and vivi.get((lato, i - 1, k)) else R.uniform(.1, .5); q1 = R.uniform(.1, .5) if i < n - 1 or lato else .2
                        for j in range(9): t = (j + .5) / 9; F.scatola(i * p + p * t, .2, k * alt - .02, p / 9 + .01, .4 * R.uniform(.85, 1), max(.06, q0 + (q1 - q0) * t ** .6 + R.uniform(-.16, .16)), R.choice([muro, muro, 'mattone']))
                        break
                    tp = terra[i % len(terra)] if lato == 0 and k == 0 else ('cieca' if lato in (2, 3) and finestra != 'grande' and (i + k) % 3 == 0 else finestra)
                    cella(F, i * p, k * alt, p, alt, muro + '#bugne' if bugnato and k == 0 else muro, tp, R.random() < luci * (3 if tp == 'vetrina' else 1), rotta=danni > 0 and R.random() < danni + .3, arco=arco and k == piani - 1, frontone=frontoni and k == 1)
                if lesene and all(vivi.get((lato, i, k), False) for k in range(piani)): F.scatola(i * p, -.12, 0, .5, .25, H, muro if finestra == 'grande' else 'cornice')
            if not danni:
                F.scatola(n * p / 2, -.1, 0, n * p + .2, .22, .7, 'pietra'); F.scatola(n * p / 2, -.12, alt - .12, n * p + .3, .3, .24, 'cornice'); F.scatola(n * p / 2, -.22, H - .15, n * p + .5, .6, .3, 'cornice')
                for i in range(n * 3): F.scatola((i + .5) * p / 3, -.25, H - .38, .22, .4, .24, 'cornice')
            else: F.scatola(n * p / 2, -.1, 0, n * p + .2, .22, .7, 'pietra')
    if danni:
        for k in range(piani):
            quota = sum(vivi.get((0, i, k), False) for i in range(campate)) / campate
            if quota: F.scatola(W * quota / 2, profondita / 2, k * alt + (0 if k else .05), W * quota, profondita - .8, .22, 'legno')
            for i in range(campate - 1):
                if vivi.get((0, i, k)) and vivi.get((0, i + 1, k)): F.scatola((i + 1) * passo, profondita * .62, k * alt, .2, profondita * .7, alt * .97, 'scialle_a' if i % 2 else 'intonaco_b')
        macerie_in(F, W * (1 - danni * .35), -1.0, W * .6 * danni + 2, 5 * danni + 2, int(260 * danni), muro)
    elif tetto == 'falda':
        z, q, o = H + .15, profondita * .3, .45; a, b = -o, W + o; c, d = -o, profondita + o; e = profondita / 2 * .8
        F.grezzo([(a, c, z), (b, c, z), (b, d, z), (a, d, z), (a + e, (c + d) / 2, z + q), (b - e, (c + d) / 2, z + q)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], copertura)
        for i in range(int(W / 1.1)):
            x = .6 + i * 1.1; t = min(1, (x - a) / e, (b - x) / e); F.tubo((x, c, z + .02), (x, c + (d - c) / 2 * t, z + q * t + .03), .035, copertura, n=4)
        for i in range(max(1, campate // 3)):
            x = W * (i + 1) / (max(1, campate // 3) + 1); F.scatola(x, 1.9, z + .5, 1.1, 1.7, 1.2, muro); F.scatola(x, 1.02, z + .8, .6, .1, .7, 'vetro'); F.scatola(x, 1.8, z + 1.7, 1.4, 2.1, .12, copertura)
    elif tetto == 'sega':
        n = max(2, round(W / 6)); p = W / n
        for i in range(n):
            x = i * p; F.grezzo([(x, 0, H), (x + p, 0, H), (x + p, 0, H + 2.4), (x, profondita, H), (x + p, profondita, H), (x + p, profondita, H + 2.4)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3)], copertura); F.scatola(x + p + .03, profondita / 2, H + .4, .08, profondita - 1, 1.7, 'luce' if R.random() < luci else 'vetro')
            for j in range(int(profondita / 1.5)): F.scatola(x + p + .09, .8 + j * 1.5, H + .4, .06, .08, 1.7, 'ferro')
            F.grezzo([(x, -.03, H), (x + p, -.03, H), (x + p, -.03, H + 2.4)], [(0, 1, 2)], muro)
    else:
        F.scatola(W / 2, profondita / 2, H, W, profondita, .2, copertura); [F.scatola(x, y, H + .2, a, b, .7, muro) for x, y, a, b in ((W / 2, .2, W, .35), (W / 2, profondita - .2, W, .35), (.2, profondita / 2, .35, profondita), (W - .2, profondita / 2, .35, profondita))]
    if not danni:
        for i in range(comignoli): x = W * (i + .7) / (comignoli + .4); F.scatola(x, profondita * .66, H, .9, .6, profondita * .3 + 1.5, 'mattone'); F.scatola(x, profondita * .66, H + profondita * .3 + 1.5, 1.05, .75, .15, 'pietra'); [F.cilindro(x + k * .22, profondita * .66, H + profondita * .3 + 1.6, .11, .4, 'ferro') for k in (-1, 1)]
        for x in (.12, W - .12): F.tubo((x, -.28, 0), (x, -.28, H), .08, 'ferro')
    if cantiere: ponteggio_in(F, 0, -1.3, W, piani, alt)
    o = F.oggetto()
    if insegna and not danni:
        testo, da, a = insegna; G = Forma(nome + '_insegna'); G.scatola((da + a) / 2 * passo, -.32, alt - .62, (a - da) * passo - .3, .14, .95, 'insegna'); G.scatola((da + a) / 2 * passo, -.33, alt - .68, (a - da) * passo - .15, .2, .07, 'ottone'); G.scatola((da + a) / 2 * passo, -.33, alt + .33, (a - da) * passo - .15, .24, .08, 'ottone'); G.oggetto(neve=0).parent = o; scritta(testo, .62, 'scritta', (da + a) / 2 * passo, -.42, alt - .15, 0, o)
    return o

def macerie_in(F, cx, cy, lx, ly, n, muro='mattone'):
    for _ in range(n):
        u, w = F.rnd.gauss(0, .38), F.rnd.gauss(0, .38); a = F.rnd.uniform(.15, .75); z = max(0, 1.5 - (u * u + w * w) * 3) * F.rnd.random()
        with F.spinta(cx + u * lx, cy + w * ly, z - .05, F.rnd.random() * 6, F.rnd.uniform(-.6, .6), F.rnd.uniform(-.6, .6)): F.scatola(0, 0, 0, a * F.rnd.uniform(.8, 2), a, a * .6, F.rnd.choice([muro, muro, 'macerie', 'mattone', 'legno']))
def ponteggio_in(F, x0, y, W, piani, alt):
    n = max(2, round(W / 2.4))
    for i in range(n + 1): [F.tubo((x0 + W * i / n, y + j, 0), (x0 + W * i / n, y + j, piani * alt + 1), .06, 'legno_chiaro', n=5) for j in (0, .95)]
    for k in range(1, piani + 1): F.scatola(x0 + W / 2, y + .5, k * alt - .9, W + .5, 1.1, .08, 'legno_chiaro'); F.tubo((x0, y, k * alt + .1), (x0 + W, y, k * alt + .1), .045, 'legno_chiaro', n=5)
    for i in range(0, n, 2): F.tubo((x0 + W * i / n, y, 0), (x0 + W * (i + 1) / n, y, alt * 2), .045, 'legno_chiaro', n=5)

def ciminiera(nome='ciminiera', alt=20, r=1.5, muro='mattone', seme=0):
    F = Forma(nome, seme); F.scatola(0, 0, 0, r * 3, r * 3, 2.6, muro); F.scatola(0, 0, 2.6, r * 3.2, r * 3.2, .3, 'pietra'); F.profilo([(2.8, r, r, 0, 0), (alt - 1.3, r * .68, r * .68, 0, 0), (alt - 1.2, r * .86, r * .86, 0, 0), (alt, r * .9, r * .9, 0, 0)], muro, 14)
    for z in range(5, int(alt) - 2, 4): F.cilindro(0, 0, z, r * (1.02 - .32 * z / alt) + .05, .22, 'ferro', n=14)
    F.cilindro(0, 0, alt, r * .6, .05, 'inchiostro', n=14); return F.oggetto()
def ponte(nome='ponte', lung=48, larg=12, campate=3, sotto=5.0, seme=0):
    """Impalcato a quota 0, lungo x. sotto: distanza dall'acqua o dalla strada."""
    F = Forma(nome, seme); F.scatola(lung / 2, 0, -.5, lung, larg, .5, 'strada'); p = lung / campate
    for s in (-1, 1):
        F.scatola(lung / 2, s * (larg / 2 - .9), 0, lung, 1.8, .16, 'marciapiede'); F.scatola(lung / 2, s * (larg / 2 + .05), -.75, lung, .2, .9, 'ferro'); F.scatola(lung / 2, s * larg / 2, 1.05, lung, .16, .1, 'ferro')
        for i in range(int(lung / .45)): F.scatola(.2 + i * .45, s * larg / 2, .15, .05, .05, .95, 'ferro')
        for i in range(int(lung / 4)): F.scatola(i * 4 + .3, s * larg / 2, .1, .32, .32, 1.25, 'pietra')
        for c in range(campate):
            q = [(c * p + p * i / 12, s * (larg / 2 - .1), -.7 - (sotto - 1.6) * (abs(i / 6 - 1) ** 2)) for i in range(13)]
            for a, b in zip(q, q[1:]): F.tubo(a, b, .2, 'ferro#nudo', n=6)
            for a in q[1:-1]: F.tubo(a, (a[0], a[1], -.6), .07, 'ferro#nudo', n=5)
    for c in range(campate + 1): F.scatola(c * p, 0, -sotto - .6, 2.2, larg + 1.2, sotto + .1, 'pietra', punta=.92)
    return F.oggetto()
