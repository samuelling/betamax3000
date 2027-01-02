# houses and streets of a square of the frame, as few numbers as will do
from common import *; import duckdb, shapely, shapely.ops; from shapely.geometry import box as sbox
C = duckdb.connect(); C.execute("LOAD spatial; SET threads=2")
def pull(fr, k, E0, S0, E1, S1, cols, more=''):      # rows with 'g' in metres east and SOUTH
    lo, la = tf(fr, 'EPSG:4326').transform(np.array([E0, E1, E0, E1]), -np.array([S0, S0, S1, S1])); x0, x1, y0, y1 = lo.min() - 2e-4, lo.max() + 2e-4, la.min() - 2e-4, la.max() + 2e-4
    q = C.execute(f"SELECT {cols}, ST_AsWKB(geometry) FROM '/home/claude/geo/pq/{fr}_{k}.parquet' WHERE ST_XMax(geometry)>{x0} AND ST_XMin(geometry)<{x1} AND ST_YMax(geometry)>{y0} AND ST_YMin(geometry)<{y1} {more}").fetchall(); names = [c.split(' ')[-1].strip() for c in cols.split(',')]; B = back(fr, 'EPSG:4326')
    G = shapely.from_wkb([bytes(r[-1]) for r in q]) if q else np.array([])
    def f(a): x, y = B.transform(a[:, 0], a[:, 1]); return np.column_stack([x, -y])
    G = shapely.transform(G, f) if len(G) else G; return [dict(zip(names, r[:-1]), g=g) for r, g in zip(q, G)]
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def lines(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'LineString' and not q.is_empty]
# ---- a house as a few boxes with roofs
def biggest(M):          # the largest rectangle full of ones: r0, r1, c0, c1
    n, m = M.shape; h = np.zeros(m + 1, 'i4'); best = (0, 0, 0, 0, 0)
    for r in range(n):
        h[:m] = np.where(M[r] > 0, h[:m] + 1, 0); st = []
        for c in range(m + 1):
            v = h[c]; s = c
            while st and st[-1][1] >= v:
                s0, v0 = st.pop(); a = v0 * (c - s0)
                if a > best[0]: best = (a, r - v0 + 1, r + 1, s0, c)
                s = s0
            st.append((s, v))
    return best
def boxes(p):
    P = np.asarray(p.exterior.coords)[:, :2]; d = np.diff(P, axis=0); l = np.hypot(*d.T); k = l > .4; d, l = d[k], l[k]
    if len(l) < 3: return []
    a = np.arctan2(d[:, 1], d[:, 0]); z = (l * np.exp(4j * a)).sum(); th = np.angle(z) / 4; c, s = math.cos(th), math.sin(th); R = np.array([[c, -s], [s, c]]); o = P.mean(0); Q = (P - o) @ R; q0 = Q.min(0); w = Q.max(0) - q0
    g = .5 if max(w) < 90 else 1. if max(w) < 220 else 2.; n, m = int(math.ceil(w[1] / g)) + 2, int(math.ceil(w[0] / g)) + 2
    if n * m > 4e5 or n < 4 or m < 4: return []
    A = np.zeros((n * 4, m * 4), 'u1'); cv2.fillPoly(A, [np.round((Q - q0) / g * 4 + 4).astype('i4')], 1)
    for r in p.interiors: cv2.fillPoly(A, [np.round(((np.asarray(r.coords)[:, :2] - o) @ R - q0) / g * 4 + 4).astype('i4')], 0)
    M = (cv2.resize(A.astype('f4'), (m, n), interpolation=cv2.INTER_AREA) > .5).astype('u1'); T = M.sum(); left = M.copy(); out = []
    if T < 6: return []
    for t in range(5):
        a_, r0, r1, c0, c1 = biggest(left)
        if a_ * g * g < (7 if t else 4) or min(r1 - r0, c1 - c0) * g < (2.0 if t else 1.6) or t and a_ < T * .05: break
        left[r0:r1, c0:c1] = 0; R0, R1, C0, C1 = r0, r1, c0, c1
        if t:      # a wing runs on into the house, so that its roof ends in the other roof and not in the air
            for q in out:
                a0, a1, b0, b1 = q
                if r0 >= a1 - 1 and r0 <= a1 + 1 and min(c1, b1) - max(c0, b0) > (c1 - c0) * .5: R0 = r0 - (a1 - a0) // 2
                elif r1 <= a0 + 1 and r1 >= a0 - 1 and min(c1, b1) - max(c0, b0) > (c1 - c0) * .5: R1 = r1 + (a1 - a0) // 2
                elif c0 >= b1 - 1 and c0 <= b1 + 1 and min(r1, a1) - max(r0, a0) > (r1 - r0) * .5: C0 = c0 - (b1 - b0) // 2
                elif c1 <= b0 + 1 and c1 >= b0 - 1 and min(r1, a1) - max(r0, a0) > (r1 - r0) * .5: C1 = c1 + (b1 - b0) // 2
        out.append((R0, R1, C0, C1))
        if left.sum() < T * .07: break
    res = []
    for R0, R1, C0, C1 in out: u = np.array([(C0 + C1) / 2 - 1, (R0 + R1) / 2 - 1]) * g + q0; e, s_ = u @ R.T + o; res.append((e, s_, (C1 - C0) * g, (R1 - R0) * g, th))
    return res
FLAT = {'commercial', 'industrial', 'medical', 'education', 'civic', 'transportation', 'service', 'entertainment', 'military'}
CITY = {'ne': [(-33800, -39400, 9000), (-36800, -42800, 6000)], 'gx': []}     # where three-deckers stand (Boston, Cambridge, Somerville): middle, how far
def houses(fr, E0, S0, E1, S1):   # -> rows: e, s, half width across the ridge, half length along it, angle ACROSS the ridge (the game adds the quarter turn), eaves, rise of the roof, kind, seed, which of its boxes
    """kinds: 0 gabled, 1 flat, 2 shed, 3 church, 4 garage, 5 masonry with a flat roof, wall to wall or a block of flats, 6 tower, 7 three-decker"""
    rows = []; n = 0; L = []
    for r in pull(fr, 'building', E0 - 30, S0 - 30, E1 + 30, S1 + 30, 'height, num_floors, class, subtype, roof_shape, has_parts, is_underground'):
        if r['is_underground'] or r['class'] == 'roof': continue
        for p in polys(r['g']): L.append((p, r))
    tree = shapely.STRtree([p for p, r in L]) if L else None; big = np.array([p.area > 26 for p, r in L])
    for k, (p, r) in enumerate(L):
            c = p.centroid
            if not (E0 <= c.x < E1 and S0 <= c.y < S1) or p.area < 7: continue
            near = tree.query(p, predicate='dwithin', distance=.45); near = [q for q in near if q != k and big[q]]; rows_ = len(near) if p.area > 30 else 0       # how many lean against it
            p = p.simplify(.25)
            if p.is_empty or p.geom_type != 'Polygon': continue
            B = boxes(p); A = p.area; h = r['height']; fl_ = r['num_floors'] or 0; cl = r['class'] or ''; st = r['subtype'] or ''; rs = r['roof_shape'] or ''; n += 1; seed = (int(abs(c.x) * 7.3) * 31 + int(abs(c.y) * 5.1) * 17) % 251 + 1
            if not B: continue
            tall = h if h else fl_ * 3.1 or None; t = tall or 0; guess = bool(h) and abs(h * 10 - round(h * 10)) > 1e-3     # (a number nobody has measured: the mean of its roof, not the ridge)
            church = cl in ('church', 'chapel', 'cathedral') or st == 'religious' and A > 90; town = max((1 - math.hypot(c.x - a, c.y - b) / q for a, b, q in CITY[fr]), default=0)
            flat = (A > 520 and (st in FLAT or not st or cl in ('apartments', 'warehouse', 'retail', 'supermarket')) and not (A < 900 and tall and tall > 6 and st == 'residential')) or t > 14
            deck = not church and A > 66 and A < 240 and rows_ < 2 and 8.4 < t < 13.2 and (rs == 'flat' or not rs and town > 0 and (fl_ == 3 or seed % 100 < 62 * min(1, town * 2.4)))
            stone = not church and not deck and (t > 7.4 and A < 560 and rows_ and (town > 0 or t > 10.5) and rs not in ('gabled', 'hipped') or t > 12.4 and A < 560 or 12.4 < t < 31 and A < 2600 and (town > .55 or st == 'residential' or cl == 'apartments') and seed % 7 > 1)
            for i, (e, s, w, l, th) in enumerate(B):
                if w > l: w, l, th = l, w, th + math.pi / 2
                a = w * l; small = A < 52 and not church and t < 5
                if deck: ev, ri, kd = (min(t, 10.6) if i == 0 else min(t, 9.4)), 0., 7
                elif church: ev, ri, kd = ((min(max(5.2, t * .42), 14) if A > 220 else 4.2) if i == 0 else 3.2), w * (.52 if A < 500 else .6), 3 if i == 0 else 0
                elif t > 44: ev, ri, kd = t, 0., 6
                elif stone: ev, ri, kd = t, 0., 5
                elif flat: ev, ri, kd = max(3.2, tall or (4.6 if A < 1800 else 6.2)), 0., 1
                elif small: ev, ri, kd = min(2.6, 1.9 + A * .012), w * (.30 + .12 * (seed % 5) / 4), 2
                else:
                    top = t + (1.7 if guess else 0); two = top > 5.7 or (not tall and A > 95 and seed % 5 < 2); ri = min(w * (.33 if two and seed % 3 else .44 if seed % 4 else .38), 4.6 if i == 0 else 3.8)
                    ev = (5.25 if two else 2.72) if i == 0 else (2.62 if a < B[0][2] * B[0][3] * .55 or not two else 5.0); kd = 0
                    if top > 8.2 and i == 0: ri = min(w * .50, 4.4); ev = min(max(top - ri, 5.25), 8.6)       # two and a half storeys: a steep roof with a room under it
                    elif top > 8.2 and i and a > B[0][2] * B[0][3] * .45: ev = 5.25
                    if i and a < 46 and l < 7.6 and w > 4.6: kd = 4       # most likely where the car stands
                rows.append((e, s, w / 2, l / 2, th % math.pi, ev, ri, kd, seed, i))
    return rows, n
# ---- streets
KIND = {'motorway': (0, 5.6), 'trunk': (1, 5.0), 'primary': (2, 4.9), 'secondary': (3, 4.3), 'tertiary': (4, 3.9), 'residential': (5, 3.1), 'unclassified': (5, 3.0), 'living_street': (5, 2.8), 'service': (6, 2.0), 'unknown': (6, 1.7), 'track': (7, 1.5), 'path': (8, .7), 'footway': (8, .7), 'cycleway': (9, 1.5), 'pedestrian': (9, 2.0), 'bridleway': (8, .8), 'steps': (8, .8)}
LEAST = lambda k: 9. if k < 7 or k == 10 else 14.      # a shorter bridge than this is a pipe under the road
def pieces(r):   # a street in the order it runs: [what, line]: 0 on the ground, 1 on a bridge; what is in a tunnel is left out
    g = r['g']; cut = {0., 1.}; fl = [(v, *(x.get('between') or [0., 1.])) for x in (r['road_flags'] or []) for v in x['values'] if v in ('is_bridge', 'is_tunnel', 'is_abandoned')]
    if r['subtype'] == 'rail': fl += [('is_bridge' if x['value'] > 0 else 'is_tunnel', *(x.get('between') or [0., 1.])) for x in (r['level_rules'] or []) if x['value']]
    if not fl: return [(0, g)]
    for _, a, b in fl: cut |= {a, b}
    out = []; c = sorted(cut); L = g.length
    for a, b in zip(c, c[1:]):
        if (b - a) * L < .05: continue
        m = (a + b) / 2; on = {v for v, p, q in fl if p <= m <= q}
        if on & {'is_tunnel', 'is_abandoned'}: continue
        out.append((int('is_bridge' in on), shapely.ops.substring(g, a, b, normalized=True)))
    return out
def sort(r):     # what kind of street, and half its width; or nothing
    if r['subtype'] == 'rail': k, w = 10, 1.6
    elif r['subtype'] == 'road' and r['class'] in KIND: k, w = KIND[r['class']]
    else: return None
    if r['subclass'] in ('driveway',): w = 1.45
    elif r['subclass'] == 'parking_aisle': w = 2.7
    elif r['subclass'] == 'link': w = min(w, 3.4)
    elif r['subclass'] in ('sidewalk', 'crosswalk', 'cycle_crossing'): return None
    return k, w
def streets(fr, E0, S0, E1, S1):  # -> [kind, half width, bridge, [[e, s], …]]
    out = []; B = sbox(E0, S0, E1, S1)
    for r in pull(fr, 'segment', E0, S0, E1, S1, "subtype, class, subclass, road_flags, level_rules"):
        q = sort(r)
        if not q: continue
        k, w = q
        for b, l in pieces(r):
            b = int(b and l.length >= LEAST(k))
            for g in lines(l.intersection(B)):
                g = g.simplify(.35 if k < 7 else .6); P = np.asarray(g.coords)[:, :2]
                if g.length < (1. if b or l.length < r['g'].length - 1 else 3.): continue
                out.append((k, w, b, P))
    return out
