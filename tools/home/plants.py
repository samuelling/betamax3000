"""The garden's plants, step one: their pictures, from Garden of Delight (assets/plants of github.com/samuelling/blackhole, drawn and modelled there), cut out and laid side by side in one.
usage: python3 tools/home/plants.py <blackhole dir> <work dir>   -> public/a/h/garden_b.webp (colour, cut), garden_n.webp (normal in rg, how much light comes through in b), <work>/atlas.json"""
import sys, json, numpy as np, cv2
SRC, OUT = sys.argv[1]+'/assets/plants/', sys.argv[2]; S = 1024
KEYS = 'hydrangea roseDA lavandula nepeta hemerocallis rudbeckia echinacea asclepias solidago schizachyrium perovskia sedum leucanthemum gaillardia liatris salvia verbena panicum coreopsis monardaF sporobolus phloxJ'.split()
im = {}
for k in KEYS:
    b, n = (cv2.imread(f'{SRC}{k}{e}.webp', cv2.IMREAD_UNCHANGED) for e in ('', '_n')); half = k == 'echinacea'; b, n = (cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if half else q for q in (b, n)); a = b[..., 3]; ys, xs = np.where(a > 0); w, h = xs.max()+9, ys.max()+9; w, h = min(w, b.shape[1]), min(h, b.shape[0]);
    im[k] = (b[:h, :w], n[:h, :w, :3], w, h, b.shape[0])
order = sorted(KEYS, key=lambda k: -im[k][3]); x = y = row = 0; at = {}; B = np.zeros((S, S, 4), np.uint8); N = np.zeros((S, S, 3), np.uint8); N[:] = (90, 128, 128)
for k in order:
    b, n, w, h, z = im[k]
    if x+w > S: x, y, row = 0, y+row, 0
    assert y+h <= S, k
    # colour bleeds out under what is cut away, so that no dark rim shows at a distance
    rgb = b[..., :3].copy(); m = (b[..., 3] > 100).astype(np.uint8); 
    for _ in range(14): g = cv2.blur(rgb.astype(np.float32)*m[..., None], (3, 3)); q = cv2.blur(m.astype(np.float32), (3, 3)); e = (q > 0) & (m == 0); rgb[e] = (g[e]/q[e][:, None]); m[e] = 1
    B[y:y+h, x:x+w, :3] = rgb; B[y:y+h, x:x+w, 3] = b[..., 3]; lum = rgb.astype(np.float32).mean(2)/255; hsv = cv2.cvtColor(rgb, cv2.COLOR_BGR2HSV); wood = (hsv[..., 0] < 22) & (hsv[..., 1] > 90) & (lum < .35); tr = np.where(wood, .12, .62+.2*lum); N[y:y+h, x:x+w] = np.dstack([tr*255, n[..., 1], n[..., 2]]).astype(np.uint8); at[k] = [int(x), int(y), int(w), int(h), int(z)]; x += w; row = max(row, h)
print('used', y+row, 'of', S); H = S if y+row > S//2 else S//2; cv2.imwrite('public/a/h/garden_b.webp', B[:H], [cv2.IMWRITE_WEBP_QUALITY, 90]); cv2.imwrite('public/a/h/garden_n.webp', N[:H], [cv2.IMWRITE_WEBP_QUALITY, 88]); json.dump({'w': S, 'h': H, 'at': at}, open(f'{OUT}/atlas.json', 'w')); cv2.imwrite(f'{OUT}/atlas.png', B)
