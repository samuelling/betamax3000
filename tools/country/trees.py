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
for n, l, qq in (('trees', C, 88), ('trees_n', N, 66)):
    a = np.concatenate(l); ok, b = cv2.imencode('.webp', a[..., [2, 1, 0, 3]], [cv2.IMWRITE_WEBP_QUALITY, qq]); open(f'public/a/c/{n}.webp', 'wb').write(b.tobytes()); print(n, a.shape, len(b) >> 10, 'kB'); g = np.full((*a.shape[:2], 3), 128, 'f4'); x = a.astype('f4'); cv2.imwrite(f'/tmp/geo/{n}.jpg', ((x[..., [2, 1, 0]] + g * (1 - x[..., 3:] / 255))).clip(0, 255).astype('u1')[:, :1536])
