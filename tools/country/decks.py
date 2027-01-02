# the bridges: python3 decks.py ne|gx [look e s]   Every street that is carried over something gets a deck, as high as the two ends of it lie, and high enough for what goes through underneath.
# It also writes the streets of every square again (vec.py), so that what is carried is no longer painted on the ground below. Run it after tiles.py.
import sys, os, json, math, gzip, struct, io, time, collections; import numpy as np, shapely; from shapely import STRtree; from shapely.geometry import LineString, Point
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vec import *; import sq
T, OUT = 4096, '/home/claude/betamax3000/public/a/c'
LOOKS = {'Longfellow': 3, 'Weeks': 3, 'Anderson Memorial': 3, 'Larz Anderson': 3, 'Western Avenue': 3, 'River Street Bridge': 3, 'Boston University Bridge': 3}
def groups(L):
    L = set(map(tuple, L)); out = []
    while L:
        q = [L.pop()]; g = []
        while q:
            a = q.pop(); g.append(a)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                b = (a[0] + d[0], a[1] + d[1])
                if b in L: L.remove(b); q.append(b)
        out.append(g)
    return out
class Ground:
    def __init__(s, fr, g):
        I = [a for a, _ in g]; J = [b for _, b in g]; s.i0, s.j0 = min(I), min(J); s.W = (max(I) + 1 - s.i0) * 512; s.H = (max(J) + 1 - s.j0) * 512; M = sq.mosaic(fr, s.i0, max(I) + 1, s.j0, max(J) + 1, ('H', 'P')); s.h = M['H']; s.p = (M['P'] - 128) / 8
    def at(s, e, z):
        x = np.clip((np.asarray(e) - s.i0 * T) / 8 - .5, 0, s.W - 1.001); y = np.clip((np.asarray(z) - s.j0 * T) / 8 - .5, 0, s.H - 1.001); a = x.astype(int); b = y.astype(int); f = x - a; g = y - b
        r = lambda A: (A[b, a] * (1 - f) + A[b, a + 1] * f) * (1 - g) + (A[b + 1, a] * (1 - f) + A[b + 1, a + 1] * f) * g
        return r(s.h), r(s.p)
key = lambda p: (round(float(p[0]) * 2), round(float(p[1]) * 2))
def near(D, p):       # the same point, give or take half a metre
    k = key(p)
    for a in (0, -1, 1):
        for b in (0, -1, 1):
            if (k[0] + a, k[1] + b) in D: return (k[0] + a, k[1] + b)
def work(fr, g):
    t0 = time.time(); G = Ground(fr, g); I = [a for a, _ in g]; J = [b for _, b in g]; E0, S0, E1, S1 = min(I) * T - 1500, min(J) * T - 1500, (max(I) + 1) * T + 1500, (max(J) + 1) * T + 1500; has = set(g)
    R = pull(fr, 'segment', E0, S0, E1, S1, 'subtype, class, subclass, name, road_flags, level_rules'); low = []; up = []
    for r in R:
        q = sort(r)
        if not q: continue
        lv = max([x['value'] for x in (r['level_rules'] or [])] or [0])
        for b, l in pieces(r):
            if b and l.length >= LEAST(q[0]): up.append([q[0], q[1], l, r['name'] or '', max(1, lv)])
            else: low.append((q[0], q[1], l))
    print(' ', len(R), 'streets,', len(up), 'pieces of bridge', round(time.time() - t0), 's', flush=True)
    # ---- where they meet: a bridge that another one joins half way is two
    ends = {}
    for u in up:
        for p in (u[2].coords[0], u[2].coords[-1]): ends.setdefault(near(ends, p) or key(p), np.array(p[:2]))
    E = []
    for k, w, l, n, lv in up:
        P = np.asarray(l.coords)[:, :2]; c = 0
        for i in range(1, len(P) - 1):
            if near(ends, P[i]): E.append([k, w, P[c:i + 1], n, lv]); c = i
        E.append([k, w, P[c:], n, lv])
    E = [e for e in E if len(e[2]) > 1 and np.hypot(*np.diff(e[2], axis=0).T).sum() > .5]; feet = set()
    LT = STRtree([l for _, _, l in low])
    for e, p in ends.items():
        for i in LT.query(Point(p).buffer(.6), predicate='intersects'):
            C_ = np.asarray(low[i][2].coords)[:, :2]
            if np.hypot(*(C_ - p).T).min() < .6: feet.add(e); break
    N = collections.defaultdict(list)
    for i, e in enumerate(E): e.append(near(ends, e[2][0])); e.append(near(ends, e[2][-1])); N[e[5]].append(i); N[e[6]].append(i)
    for n, l in N.items():
        if len(l) == 1: feet.add(n)
    for n in list(feet):
        if n in ends and len(N[n]) > 1:
            h, q = G.at(*ends[n])
            if h < .3 or q > 0: feet.discard(n)
    # ---- how high the two ends lie: where the street comes off the bridge, and a little further back
    y = {}
    for n in feet:
        h = []
        for i in N.get(n, []):
            P = E[i][2] if E[i][5] == n else E[i][2][::-1]; d = P[1] - P[0]; d = d / max(1e-6, np.hypot(*d)); q = np.array([P[0] - d * s for s in (0., 7., 13.)]); hh, pp = G.at(q[:, 0], q[:, 1]); h.append(max(hh[0], hh[1], hh[2] - .5))
        if h: y[n] = max(max(h), 2.4 if G.at(*ends[n])[0] < .3 else -99)
    L = [np.hypot(*np.diff(e[2], axis=0).T).sum() for e in E]; free = [n for n in N if n not in y]
    for n in free: y[n] = float(G.at(*ends[n])[0]) + 6
    for _ in range(4000):
        m = 0.
        for n in free:
            a = b = 0.
            for i in N[n]: o = E[i][6] if E[i][5] == n else E[i][5]; w = 1 / max(L[i], 1.); a += w * y[o]; b += w
            v = a / b; m = max(m, abs(v - y[n])); y[n] = v
        if m < .01: break
    # ---- what is underneath, and how much room it needs
    out = []; par = [(LineString(e[2]), e[1]) for e in E if e[0] < 7]; PT = STRtree([p for p, _ in par]); gone = 0
    for i, (k, w, P, n, lv, a, b) in enumerate(E):
        l = LineString(P); m = l.interpolate(.5, normalized=True)
        if k in (8, 9) and any(par[j][0].distance(m) < par[j][1] + 7.5 for j in PT.query(m.buffer(16))): gone += 1; continue       # the pavement of a bridge, and no bridge of its own
        s = np.linspace(0, L[i], max(3, int(L[i] / 5) + 1)); Q = shapely.get_coordinates(l.interpolate(s)); h, p = G.at(Q[:, 0], Q[:, 1]); t = s / L[i]; need = h + np.where(k > 6, .5, .9); wet = (p > 0) | (h < .2); need = np.where(wet, np.maximum(h, 0) + (1.6 if k in (7, 8, 9) else 3.0), need); over = []
        for j in LT.query(l, predicate='intersects'):
            kk, ww, ll = low[j]; x = l.intersection(ll)
            for q in (x.geoms if hasattr(x, 'geoms') else [x]):
                if q.geom_type != 'Point': continue
                u = l.project(q)
                if min(u, L[i] - u) < 3: continue
                over.append((u, ww)); c = {10: 6.9, 7: 3.6, 8: 3.4, 9: 3.4}.get(kk, 5.9); z = float(G.at(q.x, q.y)[0]) + c; r = np.abs(s - u) < ww + 3; need[r] = np.maximum(need[r], z)
        base = y[a] + (y[b] - y[a]) * t; f = 4 * t * (1 - t); ok = (t > .16) & (t < .84); A = float(np.max((need - base)[ok] / f[ok])) if ok.any() else 0; A = min(max(A, 0), .030 * L[i] + (1.2 if k < 7 else 2.0)); Y = base + A * f
        out.append(dict(k=k, w=w, P=P, L=L[i], y=(y[a], y[b]), A=A, wet=float(wet.mean()), clear=float(np.max(Y - np.where(wet, np.maximum(h, 0), h))), over=over, n=n, lv=lv, ends=(a in feet, b in feet), G=G, s=s, g=h, water=wet))
    print('  ', len(out), 'bridges,', gone, 'pavements,', len(feet), 'ends,', len(free), 'joints;', round(time.time() - t0), 's', flush=True); return out
def pairs(D):   # what runs side by side over the same gap rises and falls together
    C_ = [(LineString(d['P']), d['P'][-1] - d['P'][0]) for d in D]; t = STRtree([l for l, _ in C_]); up = list(range(len(D)))
    def f(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for i, d in enumerate(D):
        if d['k'] in (7, 8, 9): continue
        m = C_[i][0].interpolate(.5, normalized=True); v = C_[i][1] / max(1e-6, np.hypot(*C_[i][1]))
        for j in t.query(m.buffer(17)):
            if j == i or D[j]['k'] in (7, 8, 9) or C_[j][0].distance(m) > 17: continue
            w = C_[j][1] / max(1e-6, np.hypot(*C_[j][1]))
            if abs(v @ w) > .985 and .62 < D[j]['L'] / d['L'] < 1.6 and abs(sum(d['y']) - sum(D[j]['y'])) < 5: up[f(j)] = f(i)
    g = collections.defaultdict(list)
    for i in range(len(D)): g[f(i)].append(i)
    for l in g.values():
        if len(l) > 1:
            a = max(D[i]['A'] for i in l)
            for i in l: D[i]['A'] = a
HIGH = {'Tobin': 39., 'Bourne Bridge': 41.}       # how high they are in the middle, where the map does not say
SPOT = {'ne': [(8865, 24856, 60, (1,), 1, 41.), (-34035, -41038, 60, (0,), 2, 13.), (3024, 28647, 50, (10,), 5, 0.)], 'gx': []}       # the ones everybody knows: where, how near, what kind of street, which look, how high (src/far/decks.js draws the rest of them)
def pack(o, e0, s0):    # one square: how many; kind, half width, look, how it ends; how many points, how many piers; then the points (east, south, up) and where the piers stand (metres along it)
    b = io.BytesIO(); b.write(struct.pack('<I', len(o)))
    for d in o: b.write(struct.pack('<BBBBHH', d['k'], int(round(d['w'] * 10)), d['look'], d['ends'][0] | d['ends'][1] << 1 | (d['wet'] > .3) << 2, len(d['X']), len(d['pier'])))
    X = np.concatenate([d['X'] for d in o]) - [e0, s0, 0] if o else np.zeros((0, 3)); b.write(X.astype('<f4').tobytes()); b.write(np.array([q for d in o for q in d['pier']], '<f4').tobytes()); return b.getvalue()
def finish(d):
    l = LineString(d['P']); L, k = d['L'], d['k']; st = 12. if d['A'] > .25 and L > 30 else 1e9; cuts = {0., L}; c = 0.
    S = LineString(np.asarray(l.simplify(.12 if k < 7 or k == 10 else .2).coords)); q = np.asarray(S.coords); u = [l.project(Point(v)) for v in q]; cuts |= set(u)
    if st < L: cuts |= set(np.linspace(0, L, int(L / st) + 1))
    c = [0.]
    for v in sorted(cuts):
        if v - c[-1] > .8: c.append(v)
    c[-1] = L; c = np.array(c); X = shapely.get_coordinates(l.interpolate(c)); t = c / L; Y = d['y'][0] + (d['y'][1] - d['y'][0]) * t + d['A'] * 4 * t * (1 - t); d['X'] = np.column_stack([X, Y]); sp = d.get('spot') or ((1, L / 2) if 'Bourne Bridge' in d['n'] and k < 7 else None); d['look'] = sp[0] if sp else next((v for n, v in LOOKS.items() if n in d['n']), 0) if k < 8 else 0
    # piers: as far apart as such a bridge would have them, and none of them on a street
    G = d['G']; gap = 26. if k < 7 else 30. if k == 10 else 3.2 if k == 8 and d['clear'] < 3.5 else 16.; gap = 44. if d['wet'] > .5 and k < 7 and L > 160 else gap; n = int(L // gap); pier = []
    for i in range(1, n + 1):
        v = L * i / (n + 1)
        for o in (0, 2, -2, 4, -4, 6, -6, 8, -8):
            p = v + o
            if 3 < p < L - 3 and all(abs(p - a) > w + 1.6 for a, w in d['over']): pier.append(p); break
    if sp: pier = [p for p in pier if abs(p - sp[1]) > {1: 101, 2: 120, 5: 95}[sp[0]]]
    d['pier'] = [p for p in pier if (lambda x: float(np.interp(p, c, Y)) - max(float(G.at(x.x, x.y)[0]), 0) > (1.0 if k == 8 else 2.4))(l.interpolate(p))]; return d
def rewrite(fr, i, j, D):
    f = f'{OUT}/{fr}/{i + 64}_{j + 64}.bin'; o = sq.tile(fr, i, j); e0, s0 = i * T, j * T; st = streets(fr, e0 - 40, s0 - 40, e0 + T + 40, s0 + T + 40); b = io.BytesIO(); b.write(struct.pack('<I', len(st))); X = []; hd = []
    for k, w, br, P in st: hd.append((k | br << 7, int(round(w * 10)), len(P))); X.append(np.round((P - [e0 - 64, s0 - 64]) * 15.5).clip(0, 65535).astype('<u2'))
    if st:
        h = np.array(hd); b.write(h[:, 0].astype('u1').tobytes()); b.write(h[:, 1].astype('u1').tobytes()); b.write(h[:, 2].astype('<u2').tobytes()); Z = np.concatenate(X).astype('i4'); d = np.diff(Z, axis=0, prepend=np.zeros((1, 2), 'i4')); z = np.where(d >= 0, d * 2, -d * 2 - 1).astype('<u4')
        for c in (0, 1): v = z[:, c]; b.write((v & 255).astype('u1').tobytes()); b.write((v >> 8 & 255).astype('u1').tobytes()); b.write((v >> 16).astype('u1').tobytes())
    o['R'] = b.getvalue(); o['D'] = pack(D, e0, s0); parts = list(o.items()); body = gzip.compress(struct.pack('<4sI', b'CT01', len(parts)) + b''.join(struct.pack('<4sI', k.encode().ljust(4), len(v)) for k, v in parts) + b''.join(v for _, v in parts), 9, mtime=0); open(f, 'wb').write(body); return len(body), len(st)
if __name__ == '__main__':
    fr = sys.argv[1]; L = [tuple(a) for a in json.load(open(f'{OUT}/{fr}/list.json'))]; look = list(map(float, sys.argv[3:5])) if len(sys.argv) > 4 else None; tot = 0
    for g in groups(L):
        if look and (int(look[0] // T), int(look[1] // T)) not in g: continue
        if look: g = [a for a in g if max(abs(a[0] - look[0] // T), abs(a[1] - look[1] // T)) <= 1]
        D = work(fr, g); pairs(D)
        for d in D:
            c = next((v for n, v in HIGH.items() if n in d['n']), 0); l = LineString(d['P'])
            for e, s, r, ks, look_, v in SPOT[fr]:
                if d['k'] in ks and d['L'] > 150 and l.distance(Point(e, s)) < r: d['spot'] = (look_, float(l.project(Point(e, s)))); c = v or c
            if c > d['clear']: d['A'] = min(c - max(0, sum(d['y']) / 2), .032 * d['L'])
        for d in [d for d in D if d.get('spot', (0,))[0] == 5]:       # the span in the middle of this one is up in the air
            l = LineString(d['P']); s = d['spot'][1]; D.remove(d)
            for a, b, e in ((0, s - 84, (d['ends'][0], False)), (s + 84, d['L'], (False, d['ends'][1]))):
                if b - a > 4: f = lambda v: d['y'][0] + (d['y'][1] - d['y'][0]) * v / d['L']; D.append({**d, 'P': np.asarray(shapely.ops.substring(l, a, b).coords), 'L': b - a, 'y': (f(a), f(b)), 'A': 0., 'ends': e, 'spot': None, 'over': []})
        D = [finish(d) for d in D]; by = collections.defaultdict(list)
        for d in D: m = d['X'][len(d['X']) // 2]; by[(int(m[0] // T), int(m[1] // T))].append(d)
        if look: json.dump([dict(k=d['k'], w=d['w'], n=d['n'], L=round(d['L']), y=[round(float(v), 1) for v in d['y']], A=round(d['A'], 1), clear=round(d['clear'], 1), wet=round(d['wet'], 2), e=[bool(v) for v in d['ends']], X=np.round(d['X'], 1).tolist(), pier=[round(p) for p in d['pier']], look=d['look']) for d in D], open('/tmp/geo/decks.json', 'w')); print('looked at', len(D)); continue
        for i, j in g: n, s = rewrite(fr, i, j, by.get((i, j), [])); tot += n
        print('  ', len(g), 'squares written;', sum(len(d['X']) for d in D), 'points,', sum(len(d['pier']) for d in D), 'piers', flush=True)
    print('all', tot >> 10, 'kB')
