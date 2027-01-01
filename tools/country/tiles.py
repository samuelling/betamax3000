# cuts the country into squares of 4,096 m, 512 cells of 8 m each: python3 tiles.py ne 4 13 2 11   (east from, to; south from, to; in squares)
import sys, struct, json, gzip, time, zlib, io; from layers import *; from vec import *; from scipy import ndimage as nd
T, N, CE = 4096, 512, 8.; OUT = '/home/claude/betamax3000/public/a/c'
def fill(G, e0, s0, n, c, ss=2):      # share of every cell covered by these shapes
    A = np.zeros((n * ss, n * ss), 'u1'); k = ss / c * 16
    for g in G:
        for q in polys(g):
            a = [np.round((np.asarray(r.coords)[:, :2] - [e0, s0]) * k - 8).astype('i4') for r in [q.exterior, *q.interiors]]
            if len(a) == 1: cv2.fillPoly(A, a, 1, shift=4)
            else: B = np.zeros_like(A); cv2.fillPoly(B, a[:1], 1, shift=4); [cv2.fillPoly(B, [r], 0, shift=4) for r in a[1:]]; A |= B
    return A
def lum(a): return a[0] * .3 + a[1] * .59 + a[2] * .11
def block(fr, i0, j0, n):
    e0, s0 = i0 * T, j0 * T; m = n * N; X, Y = grid(e0, -s0, m, m, CE); t = time.time(); H = heights(X, Y, fr, CE); H = np.nan_to_num(H, nan=-20.); D = np.nan_to_num(dye(X, Y, fr, CE), nan=.02); K, TH = canopy(X, Y, fr, CE); W = cover(X, Y, fr, CE); print('  maps', round(time.time() - t, 1), 's', flush=True)
    E1, S1 = e0 + n * T, s0 + n * T; wat = pull(fr, 'water', e0, s0, E1, S1, 'subtype, class, name'); land = pull(fr, 'land', e0, s0, E1, S1, 'subtype, class, name'); use = pull(fr, 'land_use', e0, s0, E1, S1, 'subtype, class, name')
    # ---- water that lies higher than the sea: its level, and how far it is to its edge
    pond = np.zeros((m, m), 'u1'); fresh = []
    for r in wat:
        if r['subtype'] in ('ocean', 'physical', 'human_made', 'spring', 'wastewater') or r['class'] in ('swimming_pool', 'bay', 'cape', 'ocean', 'sea', 'strait', 'tidal_channel', 'fountain', 'fish_pass', 'wastewater', 'sewage'): continue
        for q in polys(r['g'] if r['g'].is_valid else r['g'].buffer(0)):
            if q.area < 260: continue
            a, b, c, d = q.bounds; x0, y0, x1, y1 = max(0, int((a - e0) / CE) - 2), max(0, int((b - s0) / CE) - 2), min(m, int((c - e0) / CE) + 3), min(m, int((d - s0) / CE) + 3)
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            nn = max(x1 - x0, y1 - y0); M = fill([q], e0 + x0 * CE, s0 + y0 * CE, nn, CE, 1)[:y1 - y0, :x1 - x0] > 0
            if not M.any(): continue
            h = H[y0:y1, x0:x1]; lv = float(np.percentile(h[M], 35))
            if lv < 1.15: continue                 # the tide comes in there: the sea fills it by itself
            rim = nd.binary_dilation(M, iterations=1) & ~M; lv = min(lv, float(np.percentile(h[rim], 12)) if rim.any() else lv); h[M] = lv; h[rim] = np.maximum(h[rim], lv + .12); pond[y0:y1, x0:x1] |= M; fresh.append(q)
    F = fill(fresh, e0, s0, m, CE, 4); d = cv2.distanceTransform(F, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - F, cv2.DIST_L2, 5); sd = cv2.resize(d * (CE / 4), (m, m), interpolation=cv2.INTER_AREA) if fresh else np.full((m, m), -99., 'f4'); del F, d
    # ---- sand, marsh
    sand = cv2.resize(fill([r['g'] for r in land if r['class'] in ('beach', 'sand', 'dune') or r['subtype'] == 'sand'], e0, s0, m, CE, 2).astype('f4'), (m, m), interpolation=cv2.INTER_AREA); L = lum(D); sand = np.maximum(sand * np.clip((L - .055) / .06, 0, 1), W[5] * np.clip((L - .09) / .05, 0, 1)); wetl = cv2.resize(fill([r['g'] for r in land if r['subtype'] == 'wetland'], e0, s0, m, CE, 1).astype('f4'), (m, m)); marsh = np.clip(np.maximum(W[7], wetl) * np.clip((2.6 - H) / .8, 0, 1), 0, 1)
    # ---- colour: under the tide the camera saw water, and what lies there when it is out is sand or mud
    ndw = (D[1] - D[3]) / (D[1] + D[3] + 1e-4); low = np.clip((.95 - H) / .5, 0, 1); wm = np.clip(np.maximum(low * np.clip((ndw + .15) / .3, 0, 1), np.clip((.1 - H) / .5, 0, 1)), 0, 1); near = cv2.GaussianBlur(marsh, (0, 0), 7); mud = np.clip((near - .10) / .25, 0, 1); rs = np.random.default_rng(5); nz = cv2.GaussianBlur(rs.standard_normal((m, m)).astype('f4'), (0, 0), 3) * 6 + cv2.GaussianBlur(rs.standard_normal((m, m)).astype('f4'), (0, 0), 12) * 18
    flat = np.array([.215, .180, .130])[:, None, None] * (1 - mud) + np.array([.088, .073, .052])[:, None, None] * mud; flat = flat * (1 + .10 * nz.clip(-2, 2)); V = D[:3] * (1 - wm) + flat * wm
    # water with a level of its own: what is seen of its bed is little. And no water's colour on its banks
    g = pond > 0; ok = (~g & (wm < .5)).astype('f4'); b = np.stack([cv2.GaussianBlur(v * ok, (0, 0), 2.) for v in V]) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 2.), .02); e = np.clip((sd + 10) / 8, 0, 1); V = np.where(ok > 0, V * (1 - e) + b * e, V); V = np.where(g, np.array([.020, .022, .018])[:, None, None], V)
    K = K * (1 - g) * np.clip((H - 1.3) / .5, 0, 1) * (1 - np.clip(sand, 0, 1) * .8); gr = (D[1] - D[0]) / (D[1] + D[0] + 1e-4); pine = np.clip((gr - .02) / .13, 0, 1)
    print('  drawn', round(time.time() - t, 1), 's; ponds', len(fresh), 'sand', round(float(sand.mean()), 3), 'marsh', round(float(marsh.mean()), 3), 'pine', round(float(pine[K > .5].mean()) if (K > .5).any() else 0, 2), flush=True)
    return dict(H=H, V=V, K=K, TH=TH, sd=sd, sand=sand, marsh=marsh, pine=pine)
def zig(a): return ((a << 1) ^ (a >> 15)).astype('u2')
def pack16(q):               # what a slope would have led one to expect, taken off; low bytes, then high ones
    q = q.astype('i4'); p = np.zeros_like(q); p[1:, 1:] = q[1:, :-1] + q[:-1, 1:] - q[:-1, :-1]; p[0, 1:] = q[0, :-1]; p[1:, 0] = q[:-1, 0]; z = zig((q - p).astype('i2')); return (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes()
def pack8(q): q = q.astype('i2'); d = q.copy(); d[:, 1:] -= q[:, :-1]; d[1:, 0] -= q[:-1, 0]; return (d & 255).astype('u1').tobytes()
def webp(rgb, q): ok, b = cv2.imencode('.webp', (rgb[::-1].transpose(1, 2, 0) * 255 + .5).clip(0, 255).astype('u1'), [cv2.IMWRITE_WEBP_QUALITY, q]); return b.tobytes()
def down(a, k): return cv2.resize(a.astype('f4'), (a.shape[1] // k, a.shape[0] // k), interpolation=cv2.INTER_AREA)
def tile(fr, i, j, L):
    e0, s0 = i * T, j * T; hs, nb = houses(fr, e0, s0, e0 + T, s0 + T); st = streets(fr, e0 - 40, s0 - 40, e0 + T + 40, s0 + T + 40)
    # no tree grows on a street, in a house or right in front of its door
    B = np.zeros((1024, 1024), 'u1'); f = lambda P: np.round((np.asarray(P) - [e0, s0]) / 4 * 16).astype('i4')
    for k, w, b, P in st: cv2.polylines(B, [f(P)], False, 255, max(1, int(round((w + (2.0 if k < 7 else .3)) / 2))), cv2.LINE_AA, 4)
    for q in hs: u = np.array([math.cos(q[4]), math.sin(q[4])]); v = np.array([-u[1], u[0]]); c = np.array(q[:2]); l, w = q[3] + 2.5, q[2] + 2.5; cv2.fillPoly(B, [f([c + u * l + v * w, c - u * l + v * w, c - u * l - v * w, c + u * l - v * w])], 255, cv2.LINE_AA, 4)
    free = 1 - down(B, 4) / 255; K = down(L['K'], 2) * np.clip(free * 1.25, 0, 1)
    H = np.round(L['H'].clip(-200, 3000) * 10).astype('i4'); parts = [('H', pack16(H)), ('P', pack8(np.round(128 - L['sd'].clip(-15.8, 15.8) * -8).clip(0, 255))), ('K', pack8(np.round(K * 15))), ('F', pack8(np.round(down(L['TH'], 4) * 4).clip(0, 255))), ('Q', pack8(np.round(down(L['pine'] * (L['K'] > .05), 4) * 15))), ('S', pack8(np.round(down(L['sand'], 2).clip(0, 1) * 15))), ('M', pack8(np.round(down(L['marsh'], 2).clip(0, 1) * 15)))]
    o = io.BytesIO(); o.write(struct.pack('<I', len(hs)))
    if hs:
        A = np.array(hs); x = np.round((A[:, 0] - e0) * 16).clip(0, 65535).astype('<u2'); z = np.round((A[:, 1] - s0) * 16).clip(0, 65535).astype('<u2'); w = np.round(A[:, 2] * 10).clip(1, 65535).astype('<u2'); l = np.round(A[:, 3] * 10).clip(1, 65535).astype('<u2'); a = np.round(A[:, 4] / math.pi * 256).astype('i4') & 255; ev = np.round(A[:, 5] * 10).clip(0, 65535).astype('<u2'); ri = np.round(A[:, 6] * 20).clip(0, 255).astype('u1')
        for v in (x, z, w, l, ev): v8 = v.view('u1').reshape(-1, 2); o.write(v8[:, 0].tobytes()); o.write(v8[:, 1].tobytes())
        for v in (a.astype('u1'), ri, A[:, 7].astype('u1'), A[:, 8].astype('u1'), A[:, 9].astype('u1')): o.write(v.tobytes())
    parts.append(('B', o.getvalue())); o = io.BytesIO(); o.write(struct.pack('<I', len(st))); X = []; hd = []
    for k, w, b, P in st: hd.append((k | b << 7, int(round(w * 10)), len(P))); X.append(np.round((P - [e0 - 64, s0 - 64]) * 15.5).clip(0, 65535).astype('<u2'))
    if st:
        h = np.array(hd); o.write(h[:, 0].astype('u1').tobytes()); o.write(h[:, 1].astype('u1').tobytes()); o.write(h[:, 2].astype('<u2').tobytes()); Z = np.concatenate(X).astype('i4'); d = np.diff(Z, axis=0, prepend=np.zeros((1, 2), 'i4')); z = (((d << 1) ^ (d >> 31)) & 0xffff | (d >> 16 & 0) ).astype('<u4')
        z = np.where(d >= 0, d * 2, -d * 2 - 1).astype('<u4')
        for c in (0, 1): v = z[:, c]; o.write((v & 255).astype('u1').tobytes()); o.write((v >> 8 & 255).astype('u1').tobytes()); o.write((v >> 16).astype('u1').tobytes())
    parts.append(('R', o.getvalue())); body = gzip.compress(struct.pack('<4sI', b'CT01', len(parts)) + b''.join(struct.pack('<4sI', k.encode().ljust(4), len(v)) for k, v in parts) + b''.join(v for _, v in parts), 9, mtime=0)
    img = webp(np.sqrt(L['V'].clip(0, 1)), 90); os.makedirs(f'{OUT}/{fr}', exist_ok=True); open(f'{OUT}/{fr}/{i + 64}_{j + 64}.bin', 'wb').write(body); open(f'{OUT}/{fr}/{i + 64}_{j + 64}.webp', 'wb').write(img); return len(body), len(img), nb, len(hs), {k: len(gzip.compress(v)) for k, v in parts}
if __name__ == '__main__':
    fr = sys.argv[1]; a, b, c, d = map(int, sys.argv[2:6]); n = 3; tot = 0
    for j0 in range(c, d, n):
        for i0 in range(a, b, n):
            if len(sys.argv) < 7 and all(os.path.exists(f'{OUT}/{fr}/{i + 64}_{j + 64}.bin') for i in range(i0, min(b, i0 + n)) for j in range(j0, min(d, j0 + n))): continue
            print('square', i0, j0, flush=True); L = block(fr, i0, j0, n)
            for j in range(j0, min(d, j0 + n)):
                for i in range(i0, min(b, i0 + n)):
                    y, x = (j - j0) * N, (i - i0) * N; r = tile(fr, i, j, {k: v[..., y:y + N, x:x + N] for k, v in L.items()}); tot += r[0] + r[1]; print('   ', i, j, r[0] >> 10, '+', r[1] >> 10, 'kB; houses', r[2], r[3], r[4] if i == i0 else '', flush=True)
    print('all', tot >> 10, 'kB')
