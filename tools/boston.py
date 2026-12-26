# The ground plan of the Battle of Boston, worked out once from src/lv/boston/map.js: where the kerbs run (streets as wide as they are, corners rounded the way kerbstones round them),
# the pavements between kerb and wall, cut into small pieces so that they can follow the ground and be broken by shells, how far every spot is from the nearest kerb, and what kind of ground it is.
#   python3 tools/boston.py            -> public/a/x/boston.json, boston.png     (pip install shapely mapbox_earcut)
import json, subprocess, sys, os, base64, numpy as np, mapbox_earcut as ec
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point
from shapely.ops import unary_union
from shapely import prepared
import shapely
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.loads(subprocess.check_output(['node', '-e', f"import('{R}/src/lv/boston/map.js').then(m=>console.log(JSON.stringify({{S:m.STREETS,M:m.MALL,C:m.COMMON,G:m.GRANARY,L:m.LAWNS,P:m.PATHS,F:m.FOUNT,Q:m.SQUARE,H:m.HOUSES.map(h=>[h.n,h.p]),B:m.BIG||[],T:m.TREES,FAR:m.FAR}})))"]))
AREA = box(-300, -262, 300, 292); CORE = box(-168, -186, 172, 176)
road = unary_union([LineString(s['p']).buffer(s['w'], cap_style='round', join_style='round', quad_segs=10) for s in J['S']])
road = road.buffer(4.2, quad_segs=10).buffer(-4.2, quad_segs=10)            # corners where two kerbs meet: a radius of four metres
road = road.buffer(-1.2).buffer(1.2).simplify(.02)
houses = unary_union([Polygon(p).buffer(0) for _, p in J['H']] + [Polygon(p).buffer(0) for p in J['B']])
green = unary_union([Polygon(J['C']).buffer(0), Polygon(J['G']).buffer(0)] + [Polygon(p).buffer(0) for p in J['L']])
square = Polygon(J['Q']).buffer(0)
mall = LineString(J['M']).buffer(7.5, cap_style='flat').difference(road)
walk = AREA.difference(road).difference(green.difference(square)).difference(houses.buffer(-.25)).buffer(-.05).buffer(.05)
# what each piece of pavement is made of: 1 brick (Beacon Hill, and everything along the Common), 0 concrete flags with a brick band, 2 the square, 3 Winter Street
S = {s['n']: s for s in J['S']}
hill = unary_union([LineString(S[n]['p']).buffer(w) for n, w in (('PARK STREET', 11), ('BEACON STREET', 12))]).difference(box(20, -300, 400, 0))
west = Polygon([(-400, 300), (-100, 232), (-34, 138), (9, 84), (-4, 78), (-30, 60), (-60, 20), (-95, -20), (-300, 30)])     # the side of Tremont Street where the Common is
kinds = [(mall, 3), (square.difference(road), 2), (unary_union([hill, west]), 1), (AREA, 0)]
V, I, K, D, idx, FULL = [], [], [], [], {}, []
line = road.boundary; shapely.prepare(line); shapely.prepare(road)
def vert(x, z, k):
    q = (round(x * 50), round(z * 50), k)
    if q not in idx: idx[q] = len(V); V.append(q[:2]); K.append(k); D.append(0)
    return idx[q]
def add(poly, k):
    for p in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        if p.geom_type != 'Polygon' or p.area < .004: continue
        rings = [np.array(p.exterior.coords[:-1])] + [np.array(r.coords[:-1]) for r in p.interiors]; v = np.concatenate(rings); e = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        t = ec.triangulate_float64(v, e).reshape(-1, 3)
        for a, b, c in t:
            A, B, C = v[a], v[b], v[c]; s = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            if abs(s) < 1e-4: continue
            I.extend([vert(*A, k), vert(*C, k), vert(*B, k)] if s > 0 else [vert(*A, k), vert(*B, k), vert(*C, k)])
left = walk
for shape, k in kinds:
    part = left.intersection(shape); left = left.difference(shape)
    for cell, zone in ((1.6, CORE), (6, None)):
        reg = part.intersection(CORE) if zone is not None else part.difference(CORE)
        if reg.is_empty: continue
        shapely.prepare(reg); x0, z0, x1, z1 = reg.bounds
        for i in range(int(np.floor(x0 / cell)), int(np.ceil(x1 / cell))):
            for j in range(int(np.floor(z0 / cell)), int(np.ceil(z1 / cell))):
                c = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                if reg.contains(c) and line.distance(c) > .6: FULL.append((i, j, k, 0 if zone is not None else 1))
                elif reg.intersects(c): add(reg.intersection(c), k)
for i, (x, z) in enumerate(V): D[i] = int(round(min(line.distance(Point(x / 50, z / 50)), 6.3) * 40))
# the kerbs: along every edge of the roadway, a point at least every metre and a half; -1 between two of them
E = []
for p in (road.geoms if hasattr(road, 'geoms') else [road]):
    for r in [p.exterior, *p.interiors]:
        r = LineString(r.coords).segmentize(1.6).intersection(AREA)
        for l in (r.geoms if hasattr(r, 'geoms') else [r]):
            if l.geom_type != 'LineString' or l.length < 1: continue
            for x, z in l.coords: E += [round(x * 100), round(z * 100)]
            E += [99999, 99999]
# a metre grid: how far to the kerb (128: on it; a tenth of a metre a step; more is pavement), and how green it is
N = 640; X, Z = np.meshgrid(np.arange(N) - 319.5, np.arange(N) - 439.5); pts = shapely.points(X.ravel(), Z.ravel())
d = shapely.distance(line, pts); d = np.where(shapely.contains(road, pts), -d, d).reshape(N, N); d = np.clip(np.round(np.clip(d, -6, 6) * 20 + 128), 0, 255).astype(np.uint8)
def field(g, s=1):
    shapely.prepare(g); b = g.boundary; q = shapely.distance(b, pts); return np.where(shapely.contains(g, pts), q, -q).reshape(N, N)
paths = unary_union([LineString(p['p']).buffer(p['w']) for p in J['P']] + [Point(*J['F']).buffer(16.5)]).buffer(1.5).buffer(-1.5)
g, w = [np.clip(np.round(np.clip(field(q), -3, 3) * 40 + 128), 0, 255).astype(np.uint8) for q in (green.difference(square), paths)]
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
v = np.array(V, np.int16); print('pavement', len(V), 'corners', len(I) // 3, 'triangles; kerb', len(E) // 2, 'points')
# whole squares as runs: which row, from where, how many, what, how big
FULL.sort(key=lambda q: (q[3], q[2], q[1], q[0])); RUN = []
for i, j, k, b in FULL:
    if RUN and RUN[-1][0] == j and RUN[-1][1] + RUN[-1][2] == i and RUN[-1][3] == k and RUN[-1][4] == b: RUN[-1][2] += 1
    else: RUN.append([j, i, 1, k, b])
print(len(FULL), 'whole squares in', len(RUN), 'runs')
import cv2; cv2.imwrite(f'{R}/public/a/x/boston.png', np.dstack([w, g, d]), [cv2.IMWRITE_PNG_COMPRESSION, 9]); print(os.path.getsize(f'{R}/public/a/x/boston.png'), 'bytes of picture')
out = dict(v=b64(v), i=b64(np.array(I, np.uint16)), k=b64(np.array(K, np.uint8)), d=b64(np.array(D, np.uint8)), e=b64(np.array(E, np.int32)), r=b64(np.array(RUN, np.int16)), cell=[1.6, 6]); assert len(V) < 65536
json.dump(out, open(f'{R}/public/a/x/boston.json', 'w'), separators=(',', ':')); import gzip; s = open(f'{R}/public/a/x/boston.json', 'rb').read(); print(len(s), 'bytes,', len(gzip.compress(s)), 'on the way')
if len(sys.argv) > 1:
    import cv2; o = np.zeros((N * 2, N * 2, 3), np.uint8); D2 = cv2.resize(d, None, fx=2, fy=2); G2 = cv2.resize(g, None, fx=2, fy=2); W2 = cv2.resize(w, None, fx=2, fy=2); o[D2 > 128] = (150, 150, 150); o[D2 <= 128] = (60, 60, 60); o[G2 > 128] = (60, 120, 60); o[(G2 > 128) & (W2 > 128)] = (120, 150, 180)
    for n_, p in J['H']: cv2.fillPoly(o, [np.round((np.array(p) + [320, 440]) * 2).astype(int)], (90, 70, 140)); cv2.polylines(o, [np.round((np.array(p) + [320, 440]) * 2).astype(int)], True, (200, 200, 255))
    for p in J['B']: cv2.fillPoly(o, [np.round((np.array(p) + [320, 440]) * 2).astype(int)], (180, 180, 60))
    for x, z in J['T']: cv2.circle(o, (int((x + 320) * 2), int((z + 440) * 2)), 4, (0, 90, 200), 1)
    cv2.imwrite(sys.argv[1], o[300:1240, 120:1240])
