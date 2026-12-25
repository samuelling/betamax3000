# The last centimetre of every surface: four square tiles that repeat (stone, painted metal, wood, grit). R: height, G: how light, B: how rough, 128 in the middle.
import numpy as np, sys, os
from numpy.fft import fft2, ifft2
N = 512; rng = np.random.default_rng(1986); X, Y = np.meshgrid(np.arange(N), np.arange(N)); f = np.fft.fftfreq(N) * N; FX, FY = np.meshgrid(f, f)
def band(lo, hi, ax=1, ay=1, p=0, seed=None):
    """noise that repeats: waves between lo and hi to the tile; ax, ay: stretched"""
    r = rng if seed is None else np.random.default_rng(seed); q = np.hypot(FX * ax, FY * ay); w = np.exp(-(np.log(np.maximum(q, 1e-3) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2 + .15)) ** 2) * np.maximum(q, 1) ** -p; w[0, 0] = 0
    a = np.real(ifft2(fft2(r.standard_normal((N, N))) * w)); return a / a.std()
def warp(a, dx, dy):
    x = X + dx; y = Y + dy; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); u = x - x0; v = y - y0; g = lambda i, j: a[(y0 + j) % N, (x0 + i) % N]; return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
def blur(a, sx, sy=None): sy = sx if sy is None else sy; return np.real(ifft2(fft2(a) * np.exp(-2 * (np.pi / N) ** 2 * ((FX * sx) ** 2 + (FY * sy) ** 2))))
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blobs(n, r0, r1, pw=2.2, asp=1.6, rough=.35, seed=1):
    """n spots of any size between r0 and r1, small ones far more often. distance to the rim in radii (0 in the middle, 1 on it), and the size of the nearest"""
    r = np.random.default_rng(seed); D = np.full((N, N), 9.); S = np.zeros((N, N)); nz = band(6, 60, seed=seed + 7)
    for _ in range(n):
        R = r0 * (1 - r.random() * (1 - (r0 / r1) ** pw)) ** (-1 / pw); cx, cy = r.random(2) * N; a = r.random() * np.pi; k = 1 + (asp - 1) * r.random(); m = int(R * 2.6 * k + 3); ix = np.arange(int(cx) - m, int(cx) + m + 1); iy = np.arange(int(cy) - m, int(cy) + m + 1); gx, gy = np.meshgrid(ix - cx, iy - cy); u = (gx * np.cos(a) + gy * np.sin(a)) / k; v = (-gx * np.sin(a) + gy * np.cos(a)) * 1; jj = np.ix_(iy % N, ix % N); d = np.hypot(u, v) / R + nz[jj] * rough * .5; t = d < D[jj]; D[jj] = np.where(t, d, D[jj]); S[jj] = np.where(t, R, S[jj])
    return np.maximum(D, 0), S
def lines(n, l0, l1, w0, w1, ang, spread, bend, seed):
    """scratches: a map of how much of one is here"""
    r = np.random.default_rng(seed); o = np.zeros((N, N))
    for _ in range(n):
        L = l0 * (l1 / l0) ** r.random(); w = w0 + (w1 - w0) * r.random() ** 2; a = ang[r.integers(len(ang))] + r.normal() * spread; c = r.normal() * bend / L; k = .25 + .75 * r.random(); x, y = r.random(2) * N; n_ = int(L * 1.6); t = np.linspace(-.5, .5, n_); th = a + c * t * L; px = x + np.cumsum(np.cos(th)) * L / n_; py = y + np.cumsum(np.sin(th)) * L / n_; s = k * np.minimum(1, (.5 - np.abs(t)) * 5) * (.75 + .25 * np.sin(t * L * .23 + r.random() * 6)); m = int(np.ceil(w + 1.5))
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                qx = np.floor(px).astype(int) + i; qy = np.floor(py).astype(int) + j; d = np.hypot(qx - px, qy - py); v = s * np.clip(1.15 - d / w, 0, 1); np.maximum.at(o, (qy % N, qx % N), v)
    return o
def worley(cells, seed, jit=.9):
    r = np.random.default_rng(seed); c = N / cells; P = (r.random((cells, cells, 2)) - .5) * jit + .5; I = r.random((cells, cells)); gx = X / c; gy = Y / c; ix = np.floor(gx).astype(int); iy = np.floor(gy).astype(int); a = np.full((N, N), 9.); b = np.full((N, N), 9.); id_ = np.zeros((N, N))
    for j in range(-1, 2):
        for i in range(-1, 2): q = P[(iy + j) % cells, (ix + i) % cells]; d = np.hypot(ix + i + q[..., 0] - gx, iy + j + q[..., 1] - gy); t = d < a; b = np.where(t, a, np.minimum(b, d)); id_ = np.where(t, I[(iy + j) % cells, (ix + i) % cells], id_); a = np.where(t, d, a)
    return a, b, id_
def norm(h, a, r): return h, a, r
# ---- stone: plaster, concrete, brick, rock. Sand, the holes air left, a few hair cracks
def stone():
    h = band(50, 230) * .30 + band(18, 60) * .32 + band(5, 16) * .30; d, S = blobs(230, 1.3, 9., 2.1, 1.7, .30, 11); pit = 1 - sst(.55, 1.12, d); rim = np.exp(-((d - 1.25) / .22) ** 2) * (S > 2); h = h - pit * np.minimum(S, 7) * .78 + rim * .30
    g = band(3, 9, seed=5); g2 = band(3, 8, seed=6); c = np.abs(warp(band(1.5, 4, seed=9), g * 5, g2 * 5)); cr = (1 - sst(.004, .024, c)) * sst(.35, .9, band(1, 3, seed=10)); h = h - cr * 2.6
    e, SE = blobs(420, .9, 3.4, 2.4, 1.3, .2, 12); sp = 1 - sst(.7, 1.05, e); tone = np.random.default_rng(3).random((N, N)); a = band(40, 200) * .045 + band(8, 30) * .040 + band(2, 6) * .030 - pit * .30 - cr * .42; a += sp * np.sign(band(20, 60, seed=13)) * .13
    return h, a, band(10, 60) * .035 + pit * .12
# ---- metal under paint: the skin of the paint, scratches, chips with a raised lip
def metal():
    peel = band(30, 85) * .19 + band(12, 28) * .16; s = lines(150, 14, 210, .55, 1.05, [.3, .5, 1.9, 2.6], .5, .5, 21); s2 = lines(16, 60, 420, 1.0, 1.9, [.1, .35, 2.9], .22, .3, 22); hair = lines(420, 18, 130, .45, .6, [0, .8, 1.6, 2.4], .9, 1.2, 23)
    d, S = blobs(54, 1.5, 12., 1.7, 2.2, .62, 24); chip = 1 - sst(.80, 1.0, d); lip = np.exp(-((d - 1.13) / .13) ** 2) * (S > 1.8); h = peel - s * 1.5 - s2 * 2.8 - hair * .5 - chip * 2.1 + lip * .8 + chip * band(40, 160) * .35
    a = band(60, 220) * .016 + band(3, 10) * .030 + s * .13 + s2 * .20 + hair * .055 - chip * .40 + chip * band(20, 80) * .07 - lip * .05; run = band(5, 40, 1, .10) * .022; a += run; r = band(2, 9) * .075 + s * .14 + s2 * .16 + hair * .07 + chip * .34 + band(40, 150) * .02; return h, a, r
# ---- wood: the grain runs from top to bottom
def wood():
    b = band(2, 6, 1, 3) * 13; ring = np.sin((X / N * 2 * np.pi * 9 + b * .16)); fib = band(60, 250, 1, 26) * .42 + band(20, 70, 1, 22) * .40; big = band(5, 16, 1, 9) * .5; h = fib + big * .5 + ring * .35
    c = np.abs(warp(band(4, 12, 1, 30, seed=31), band(3, 8, seed=32) * 2, 0)); cr = (1 - sst(.006, .045, c)) * sst(.55, 1.2, band(2, 6, 1, 2.2, seed=33)); p = sst(1.9, 2.6, band(90, 240, 1, 20, seed=34)); h = h - cr * 4.2 - p * 1.1; a = fib * .060 + big * .055 + ring * .030 - cr * .55 - p * .16 + band(3, 9) * .028; return h, a, band(6, 30, 1, 8) * .05 + cr * .1
# ---- grit: roofing felt, tar with stones in it
def grit():
    a1, b1, i1 = worley(74, 41); a2, b2, i2 = worley(118, 42); g1 = sst(.02, .30, b1 - a1); g2 = sst(.02, .30, b2 - a2); up = i1 > .30; h = np.where(up, .6 + 1.5 * g1 * (1.1 - a1) + i1 * .7, g2 * .8 * (1.1 - a2)); h = blur(h, .55); t = np.where(up, (np.random.default_rng(8).permutation(4096) / 4096.)[(i1 * 4095).astype(int)], i2); a = (t - .5) * .62 + np.where(up, (g1 - 1) * .38, (g2 - 1) * .34 - .10) + band(3, 10) * .035; return h, a, (t - .5) * .10
if __name__ == '__main__':
    from PIL import Image
    out = []
    for n, fn in (('stone', stone), ('metal', metal), ('wood', wood), ('grit', grit)):
        h, a, r = fn(); h = h - h.mean(); a = a - a.mean(); r = r - r.mean(); k = np.percentile(np.abs(h), 99.7); print(n, 'height', h.std().round(2), k.round(2), 'light', a.std().round(3), np.percentile(np.abs(a), 99.8).round(2), 'rough', r.std().round(3)); H = np.clip(h / 6., -1, 1); q = lambda v, s: np.clip(np.round(128 + 127 * v / s), 0, 255).astype(np.uint8); out.append(np.dstack([q(H, 1), q(np.clip(a, -.6, .6), .6), q(np.clip(r, -.5, .5), .5)]))
        # what it looks like, lit from the side
        g = 1.0; sx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * g; sy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * g; nn = np.dstack([-sx * .55, -sy * .55, np.ones_like(sx)]); nn /= np.linalg.norm(nn, axis=2)[..., None]; L = np.array([-.62, -.52, .58]); L /= np.linalg.norm(L); dif = np.clip(nn @ L, 0, 1); hv = L + np.array([0, 0, 1]); hv /= np.linalg.norm(hv); sp = np.clip(nn @ hv, 0, 1) ** (60 if n == 'metal' else 18) * (.5 if n == 'metal' else .08); base = dict(stone=(.50, .48, .44), metal=(.10, .20, .30), wood=(.44, .34, .24), grit=(.20, .19, .185))[n]; im = np.array(base) * (1 + a[..., None]) * (dif * 1.5 + .25)[..., None] + sp[..., None]; Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'p_{n}.png')
    im = Image.fromarray(np.vstack(out)); im.save('mic.png'); [im.save(f'mic_{q}.webp', quality=q, method=6) for q in (60, 75, 85)]; print({q: os.path.getsize(f'mic_{q}.webp') // 1024 for q in (60, 75, 85)})
    p = [Image.open(f'p_{n}.png') for n in ('stone', 'metal', 'wood', 'grit')]; o = Image.new('RGB', (1024 + 8, 1024 + 8)); [o.paste(q, ((i % 2) * 520, (i // 2) * 520)) for i, q in enumerate(p)]; o.save('p.png')
