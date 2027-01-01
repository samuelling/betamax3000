"""One sheet for everything that is painted steel, out of scans from Poly Haven (CC0: rusty_metal_04, rusty_metal_05, blue_metal_plate). It does not hold colours but questions:
r: where the paint comes off first (0) and last (1), so that as much of it can be gone as somebody wants; g: the grain of the rust; b: the runs of rust that hang down from those places, longer the deeper the place. And the second sheet: which way
it is bent, and how dull. usage: steel.py <folder with the scans>   -> public/a/x/steel_b.webp, steel_n.webp"""
import sys, numpy as np, cv2
S = sys.argv[1]; N = 1024; rd = lambda n, s: cv2.resize(cv2.imread(f'{S}/{n}_{s}.jpg').astype(np.float32)/255, (N, N), interpolation=cv2.INTER_AREA)[..., ::-1]; lum = lambda a: a@np.array([.3, .55, .15], np.float32)
def rank(a): o = np.argsort(a, axis=None); r = np.empty(a.size, np.float32); r[o] = np.linspace(0, 1, a.size); return r.reshape(a.shape)
wrap = lambda a, s: cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[N:2*N, N:2*N]
a = rd('rusty_metal_04', 'diff'); L = lum(a); red = a[..., 0]-a[..., 2]; paint = L-.9*np.clip(red, 0, 1); paint = .80*paint+.20*wrap(paint, 5); flat = paint-wrap(paint, 130)*.75; fl = rank(flat)                                     # as much bare steel on one side of the sheet as on the other
c = rd('rusty_metal_05', 'diff'); g = lum(c); g = g-wrap(g, 60); g = np.clip(.5+g*1.7, 0, 1)
r_ = np.random.default_rng(5); cw = np.exp(wrap(np.repeat(r_.normal(size=(1, N)), N, 0).astype(np.float32), 1.6)*3.2)*.00042; fine = np.minimum(fl, 1); st = fine.copy()   # under every place where the paint is off a run of rust: the lowest of what lies above, plus so much for every step down (rows count upwards on a wall)
for _ in range(420): st = np.minimum(st, np.roll(st, -1, 0)+cw)
st = np.minimum(1, .75*st+.25*cv2.blur(np.tile(st, (3, 3)), (9, 1))[N:2*N, N:2*N])
to = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.maximum(v, 1e-6)**(1/2.4)-.055)                              # (it is read as a picture, so it has to be written as one)
cv2.imwrite('public/a/x/steel_b.webp', (np.stack([to(st), to(g), to(fl)], -1)*255+.5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
n = rd('rusty_metal_04', 'nor_gl'); q = rd('blue_metal_plate', 'diff'); sc = lum(q); sc = sc-wrap(sc, 24); ro = lum(rd('rusty_metal_04', 'rough')); ro = ro-wrap(ro, 80); r = np.clip(.5+ro*.9+sc*1.6, 0, 1)
cv2.imwrite('public/a/x/steel_n.webp', (np.stack([r, n[..., 1], n[..., 0]], -1)*255+.5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90]); import os; print([os.path.getsize(f'public/a/x/steel_{k}.webp')//1024 for k in 'bn'], 'KB'); cv2.imwrite('/tmp/port/steel.jpg', np.hstack([(np.stack([st, g, fl], -1)*255).astype(np.uint8), cv2.imread('public/a/x/steel_n.webp')])[:, :, :])
