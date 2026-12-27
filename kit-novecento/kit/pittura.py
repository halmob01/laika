"""Trasforma un render in un dipinto: pennellate vere, dalle larghe alle sottili, che seguono le forme.
Uso: python -m kit.pittura render.png maschera.png uscita.png [--forza 1.0]"""
import argparse
import cv2, numpy as np

def pennelli(n=7, seme=3):
    r = np.random.default_rng(seme); P = []
    for _ in range(n):
        h, w = 40, 128; y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(0, 1, w)[None]; setole = cv2.GaussianBlur(r.random((h, 1)).astype(np.float32), (1, 5), 0); setole = (setole - setole.min()) / np.ptp(setole); graf = cv2.resize(r.random((h, 9)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        fine = np.clip((1 - x) * 4.5 - (1 - setole) * 2.2 * graf, 0, 1); testa = np.clip(x * 14 - (1 - setole) * .6, 0, 1); bordo = np.clip((1 - np.abs(y)) * 4.5 - graf * .6, 0, 1); P.append(((fine * testa * bordo).astype(np.float32), (setole * .6 + graf * .4 - .5).astype(np.float32)))
    return P
def dipingi(img, mask, forza=1.0, seme=1, setole=.06, varia=.05, tutto=1.0, disegno=1.0, misura=1.0):
    """img: BGR float 0-1. mask: 0-1, dove servono tratti piccoli."""
    r = np.random.default_rng(seme); H, W = img.shape[:2]; k = W / 2400; P = pennelli(); g = cv2.cvtColor(img.astype(np.float32), cv2.COLOR_BGR2GRAY); g = cv2.GaussianBlur(g, (0, 0), 1.6 * k); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); b = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * k)
    J11, J22, J12 = b(gx * gx, 7 * misura), b(gy * gy, 7 * misura), b(gx * gy, 7 * misura); ang = .5 * np.arctan2(2 * J12, J11 - J22) + np.pi / 2; coer = np.sqrt((J11 - J22) ** 2 + 4 * J12 ** 2) / (J11 + J22 + 1e-7)
    tela = cv2.GaussianBlur(img, (0, 0), 14 * k).astype(np.float32); alt = np.zeros((H, W), np.float32); M = cv2.dilate(mask.astype(np.float32), np.ones((int(9 * k) | 1,) * 2)); M = b(M, 3)
    for raggio, lung, soglia, opac in ((26, 2.8, 0, .95), (14, 3, .03, .95), (7, 3.4, .036, .94), (3.4, 4, .045, .92)):
        R = max(1.2, raggio * k * misura * (.6 + .4 * forza)); rif = cv2.GaussianBlur(img, (0, 0), R * .55).astype(np.float32); passo = R * .95; ys, xs = np.mgrid[0:H:passo, 0:W:passo]; q = np.stack([xs.ravel(), ys.ravel()], 1) + r.uniform(-.5, .5, (xs.size, 2)) * passo; r.shuffle(q); err = cv2.GaussianBlur(np.abs(tela - rif).mean(2), (0, 0), R * .5)
        for cx, cy in q:
            ix, iy = min(W - 1, max(0, int(cx))), min(H - 1, max(0, int(cy)))
            if err[iy, ix] < soglia * tutto * (1 - .55 * M[iy, ix]) or raggio > 12 and M[iy, ix] > .6: continue
            a = ang[iy, ix] if coer[iy, ix] > .25 else .55 + r.normal(0, .5); a += r.normal(0, .12); L = R * lung * r.uniform(.6, 1.15) * (1 - .5 * M[iy, ix]); s = R * 2 * r.uniform(.8, 1.15); al, st = P[r.integers(len(P))]
            c, n = np.cos(a), np.sin(a); mz = int(np.hypot(L, s) / 2) + 2; x0, x1, y0, y1 = max(0, ix - mz), min(W, ix + mz), max(0, iy - mz), min(H, iy + mz); sx, sy = L / 128, s / 40; A = np.float32([[c * sx, -n * sy, cx - x0 - c * L / 2 + n * s / 2], [n * sx, c * sy, cy - y0 - n * L / 2 - c * s / 2]]); dim = (x1 - x0, y1 - y0)
            if dim[0] < 2 or dim[1] < 2: continue
            m = cv2.warpAffine(al, A, dim, flags=cv2.INTER_AREA if sx < .5 else cv2.INTER_LINEAR) * opac; t = cv2.warpAffine(st, A, dim); col = rif[iy, ix] * (1 + r.normal(0, varia)) + r.normal(0, varia * .12, 3); z = tela[y0:y1, x0:x1]; z += (col.astype(np.float32) * (1 + setole * t[..., None]) - z) * m[..., None]; h = alt[y0:y1, x0:x1]; h += (t + .5 - h) * m
    mix = np.clip(.12 + .74 * M, 0, .86)[..., None] * disegno / max(.6, forza); inciso = cv2.detailEnhance((np.clip(img, 0, 1) * 255).astype(np.uint8), sigma_s=6, sigma_r=.12).astype(np.float32) / 255; q = np.clip(M * 1.3, 0, 1)[..., None]; out = tela * (1 - mix) + (inciso * (1 - q) + np.clip(img, 0, 1) * q) * mix   # sotto resta il disegno
    hx, hy = cv2.Sobel(b(alt, .7), cv2.CV_32F, 1, 0), cv2.Sobel(b(alt, .7), cv2.CV_32F, 0, 1); return np.clip(out * (1 + np.clip(-(hx + hy) * .02 * forza, -.05, .05))[..., None], 0, 1)
def colore(o, ombre=(.25, .17, .08), contrasto=1.0, satura=1.02, vignetta=.28, neri=.075, gamma=1.22):
    """Ombre verso il blu petrolio, neri mai pieni, colori spenti (misurati sui riferimenti), bordi più scuri. BGR."""
    g = o.mean(2, keepdims=True); o = o + np.array(ombre) * .32 * (1 - np.clip(g * 2.2, 0, 1)); o = g + (o - g) * satura; o = np.clip(o, 0, 1); o = np.clip((o - .4) * contrasto + .4, 0, 1); o = o ** gamma; o = np.array([1.12, 1.0, .96]) * neri + o * (1 - neri); H, W = o.shape[:2]; y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; return np.clip(o * (1 - vignetta * np.clip((x * x + y * y) / 2, 0, 1) ** 1.4)[..., None], 0, 1)
def esegui(a, m, u, forza=1.0, **k):
    i = cv2.imread(str(a)).astype(np.float32) / 255; q = cv2.imread(str(m), 0); q = np.zeros(i.shape[:2], np.float32) if q is None else q.astype(np.float32) / 255; cv2.imwrite(str(u), (colore(dipingi(i, q, forza), **k) * 255).astype(np.uint8))
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('render'); p.add_argument('maschera'); p.add_argument('uscita'); p.add_argument('--forza', type=float, default=1); A = p.parse_args(); esegui(A.render, A.maschera, A.uscita, A.forza)
