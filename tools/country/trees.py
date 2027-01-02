# one sheet of trees out of the sheets four chapters make for themselves (body/sheet.js): python3 trees.py sandwich.json ash.json boston.json ranch.json
import sys, json, gzip, base64, numpy as np, cv2
WANT = ['pine_0', 'pine_1', 'pine_2', 'pine_3', 'wp_0', 'cedar_1', 'roak_0', 'maple_0', 'maple_1', 'maple_2', 'elm_0', 'oak_0']; got = {}
for f in sys.argv[1:]:
    d = json.load(open(f)); n = len(d['rows']); I = [np.frombuffer(gzip.decompress(base64.b64decode(b)), 'u1').reshape(d['h'], d['w'], 4)[::-1] for b in d['img']]; H = d['h'] // n
    for r, (k, w, y0, y1) in enumerate(d['rows']):
        if k in WANT and k not in got: a = (n - 1 - r) * H; got[k] = (w, y0, y1, [i[a:a + H] for i in I])
rows, C, N = [], [], []
for k in WANT:
    w, y0, y1, (c, m) = got[k]; al = c[..., 3].astype('f4') / 255; H, W = al.shape; full = (al.reshape(H, 8, W // 8) > .4).mean((1, 2)); top = full.max(); b = next(i for i in range(H - 1, 0, -1) if full[i] > top * .42); rows.append([round(w, 3), round(y0, 3), round(y1, 3), round(1 - b / H, 3)]); C.append(c); N.append(m); print(k, rows[-1], 'colour', (c[..., :3][al > .8].astype('f4').mean(0) / 255).round(2) ** 2)
json.dump(rows, open('public/a/c/trees.json', 'w'))
# The sheets hold colour times cover. Written like that, the noise of the compression gets divided by next to nothing at the edge of every leaf, and by night the woods were full of sparks.
# So: the plain colour, carried on outwards to where there is no leaf, and the cover by itself. (The browser throws nothing of it away as long as nobody asks it to multiply.)
def carry(x, w):
    """x: colour, w: how much it counts. Empty spots get what their surroundings have, from the nearest level down that knows something"""
    L = [(x * w[..., None], w)]
    while min(L[-1][1].shape) > 1: a, b = L[-1]; h, v = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; L.append(tuple(q[:h, :v].reshape(h // 2, 2, v // 2, 2, *q.shape[2:]).mean((1, 3)) for q in (a, b)))
    o = L[-1][0] / np.maximum(L[-1][1], 1e-4)[..., None]
    for a, b in L[-2::-1]: u = cv2.resize(o, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR); k = np.minimum(b * 4, 1)[..., None]; o = a / np.maximum(b, 1e-4)[..., None] * k + u * (1 - k)
    return o
def cells(a, f): h = a.shape[0] // len(WANT); v = a.shape[1] // 8; return np.concatenate([np.concatenate([f(a[r * h:r * h + h, i * v:i * v + v]) for i in range(8)], 1) for r in range(len(WANT))])
from PIL import Image
A = np.concatenate(C).astype('f4') / 255; B = np.concatenate(N).astype('f4') / 255; cov = A[..., 3:]; X = np.concatenate([A, B], 2)
def one(q): w = q[..., 3]; w1 = np.where(w > .2, w, 0); s = q / np.maximum(w, .2)[..., None]; return carry(np.concatenate([s[..., :3], s[..., 4:8]], 2), w1)
Y = cells(X, one).clip(0, 1)
for n, a, qq in (('trees', np.concatenate([Y[..., :3], cov], 2), 88), ('trees_n', Y[..., 3:7], 66)):
    f = f'public/a/c/{n}.webp'; u = (a * 255 + .5).astype('u1'); Image.fromarray(u, 'RGBA').save(f, quality=qq, method=6, exact=True, alpha_quality=100 if n == 'trees' else 70); import os; print(n, u.shape, os.path.getsize(f) >> 10, 'kB'); Image.fromarray(u[..., :3]).save(f'/tmp/geo/{n}_plain.jpg', quality=90)
