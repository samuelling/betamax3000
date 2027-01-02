# what places are called round the port of Galveston: python3 names4.py
import duckdb, pyproj, json, math
from shapely import wkb; from shapely.ops import transform
T = pyproj.Transformer.from_crs('EPSG:4326', '+proj=tmerc +lat_0=29.35 +lon_0=-94.85 +k=1 +x_0=0 +y_0=0 +ellps=WGS84', always_xy=True); OUT = '/home/claude/betamax3000/public/a/c/gx/names.json'
def q(la, lo): x, y = T.transform(lo, la); return round(x), round(-y)
K = {'beach', 'bay', 'cape', 'island', 'lake', 'golf_course', 'marina', 'harbour', 'ferry_terminal', 'airport', 'park', 'cemetery', 'university', 'stadium', 'nature_reserve', 'college'}; c = duckdb.connect(); best = {}
for t in ('water', 'land', 'land_use', 'infrastructure'):
    for s, k, n, g in c.execute(f"select subtype, class, name, geometry from '/home/claude/geo/pq/gx_{t}.parquet' where name is not null and name<>''").fetchall():
        if k not in K or len(n) > 26 or '(' in n or n.isupper() or any(ch.isdigit() for ch in n): continue
        try: p = transform(T.transform, wkb.loads(bytes(g)))
        except Exception: continue
        m = p.representative_point(); e, s_ = m.x, -m.y; b = p.bounds; sz = max(b[2] - b[0], b[3] - b[1])
        if max(abs(e - 5220), abs(s_ - 4613)) > 9500 or sz < {'park': 260, 'lake': 260, 'island': 200, 'beach': 90, 'cemetery': 260, 'university': 300, 'nature_reserve': 500}.get(k, 0): continue
        r = {'cape': 260, 'bay': min(900, max(300, sz * .45)), 'marina': 180, 'ferry_terminal': 200}.get(k, min(900, max(150, sz * .45))); o = best.get(n)
        if o is None or sz > o[4]: best[n] = [n, round(e), round(s_), round(r), sz, k]
HAND = [('The Strand', 29.3067, -94.7930, 260), ('Pier 21', 29.3100, -94.7935, 130), ('The ship channel', 29.3135, -94.7900, 320), ('Pelican Island', 29.3270, -94.8130, 900), ('Seawolf Park', 29.3345, -94.7795, 260), ('The East End', 29.3050, -94.7800, 420), ('The Seawall', 29.2890, -94.7850, 420), ('The Seawall', 29.2780, -94.8040, 420), ('Pleasure Pier', 29.2850, -94.7890, 200), ('Stewart Beach', 29.2975, -94.7690, 300), ('East Beach', 29.3240, -94.7370, 520), ('Bolivar Roads', 29.3450, -94.7600, 800), ('Port Bolivar', 29.3760, -94.7590, 620), ('The Texas City Dike', 29.3660, -94.8350, 620), ('Galveston Bay', 29.3900, -94.8200, 1500), ('The Gulf', 29.2700, -94.7300, 3000), ('Offatts Bayou', 29.2790, -94.8500, 620), ('Broadway', 29.2975, -94.7960, 260), ('The Causeway', 29.2960, -94.8860, 420), ('Galveston', 29.2950, -94.8050, 1500), ('The grain elevator', 29.3080, -94.8070, 200)]
hand = [[n, *q(a, o), r] for n, a, o, r in HAND]; names = {h[0] for h in hand}; B = [[n, e, s, r] for n, e, s, r, sz, k in best.values() if n not in names]; json.dump(hand + B, open(OUT, 'w'), separators=(',', ':')); print(len(hand), len(B)); print(' | '.join(f'{b[0]}' for b in B))
