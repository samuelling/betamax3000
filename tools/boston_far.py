#!/usr/bin/env python3
"""The city beyond the streets one can walk in: where the harbour and the river are, the parks, and the rows of houses of every neighbourhood, laid along the streets that are really there.
   python3 tools/boston_far.py [plan.png]  ->  public/a/x/boston_far.bin (rows, trees: columns of 16-bit numbers, nearest first) and boston_far.png (R: how far to the water, G: parks, B: how closely it is built)"""
import json, math, random, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, Point, box, LineString
from shapely.strtree import STRtree
from shapely.affinity import rotate, translate
from shapely.prepared import prep
from shapely.ops import unary_union
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rnd = random.Random(1630)
def P(la, lo): return ((lo + 71.0624) * 82262 - 25, -(la - 42.3564) * 111080 + 96)
def poly(*l): return Polygon([P(*q) for q in l])
M = json.loads(subprocess.check_output(['node', '-e', f"import('{R}/src/lv/boston/map.js').then(m=>console.log(JSON.stringify({{F:m.FAR,H:m.HOUSES.map(h=>h.p),B:(m.BIG||[]).map(b=>b[0]),T:m.TOWER?.p}})))"]))
# ---- water: the harbour, the Charles, the Mystic, Fort Point Channel. Counter-clockwise from the North End
river = poly((42.3672,-71.0712),(42.3668,-71.0750),(42.3627,-71.0790),(42.3585,-71.0880),(42.3573,-71.0925),(42.3540,-71.1030),(42.3535,-71.1106),(42.3570,-71.1160),(42.3640,-71.1170),(42.3640,-71.1200),(42.3560,-71.1185),(42.3520,-71.1115),(42.3512,-71.0990),(42.3519,-71.0895),(42.3540,-71.0830),(42.3558,-71.0772),(42.3578,-71.0742),(42.3611,-71.0726),(42.3660,-71.0692))
lock = poly((42.3672,-71.0712),(42.3660,-71.0692),(42.3672,-71.0662),(42.3686,-71.0612),(42.3692,-71.0560),(42.3720,-71.0530),(42.3722,-71.0560),(42.3709,-71.0606),(42.3712,-71.0640),(42.3698,-71.0690))
harbour = poly((42.3692,-71.0562),(42.3681,-71.0513),(42.3650,-71.0490),(42.3622,-71.0496),(42.3606,-71.0492),(42.3602,-71.0476),(42.3596,-71.0492),(42.3588,-71.0486),(42.3567,-71.0496),(42.3545,-71.0508),(42.3520,-71.0533),(42.3486,-71.0567),(42.3452,-71.0590),(42.3450,-71.0578),(42.3487,-71.0553),(42.3522,-71.0512),(42.3540,-71.0489),(42.3549,-71.0446),(42.3522,-71.0418),(42.3510,-71.0385),(42.3486,-71.0365),(42.3506,-71.0330),(42.3478,-71.0250),(42.3445,-71.0195),(42.3390,-71.0095),(42.3340,-71.0130),(42.3300,-71.0290),(42.3270,-71.0480),(42.3180,-71.0420),(42.3050,-71.0350),(42.2850,-71.0300),(42.2700,-70.9950),(42.2600,-70.9400),(42.2700,-70.8600),(42.4300,-70.8600),(42.4250,-70.9300),(42.4080,-70.9850),(42.3850,-70.9700),(42.3700,-70.9880),(42.3560,-70.9950),(42.3460,-71.0050),(42.3500,-71.0180),(42.3600,-71.0230),(42.3625,-71.0330),(42.3638,-71.0395),(42.3680,-71.0393),(42.3725,-71.0436),(42.3790,-71.0420),(42.3850,-71.0280),(42.3858,-71.0300),(42.3800,-71.0452),(42.3850,-71.0510),(42.3900,-71.0660),(42.3930,-71.0750),(42.3910,-71.0760),(42.3850,-71.0650),(42.3812,-71.0560),(42.3785,-71.0490),(42.3745,-71.0492),(42.3722,-71.0532))
isl = [Point(*P(a, b)).buffer(1, 32) for a, b in []]
def ell(la, lo, rx, rz, a): x, z = P(la, lo); e = Point(0, 0).buffer(1, 24); from shapely.affinity import scale as S; return translate(rotate(S(e, rx, rz), a, origin=(0, 0)), x, z)
land = [ell(42.3245,-70.9860,260,560,20), ell(42.3160,-71.0060,300,700,-35), ell(42.3230,-70.9640,240,1100,-50), ell(42.3510,-70.9590,500,900,-25), ell(42.3300,-70.9300,250,330,0), ell(42.3050,-70.9200,420,900,30)]
water = unary_union([river, lock, harbour]).buffer(0)
for i in land: water = water.difference(i)
# ---- parks
parks = [poly((42.3556,-71.0697),(42.3524,-71.0680),(42.3521,-71.0706),(42.3546,-71.0718)), poly((42.3565,-71.0655),(42.3560,-71.0697),(42.3524,-71.0680),(42.3522,-71.0650),(42.3532,-71.0644),(42.3560,-71.0630)), poly((42.3611,-71.0726),(42.3578,-71.0742),(42.3558,-71.0772),(42.3540,-71.0830),(42.3519,-71.0895),(42.3512,-71.0890),(42.3532,-71.0826),(42.3549,-71.0768),(42.3570,-71.0731),(42.3608,-71.0712)),
  poly((42.3770,-71.0620),(42.3770,-71.0596),(42.3757,-71.0596),(42.3757,-71.0620)), ell(42.3385,-71.0130,300,220,0), poly((42.3690,-71.0720),(42.3700,-71.0690),(42.3712,-71.0650),(42.3720,-71.0660),(42.3706,-71.0720)), *land]
green = unary_union(parks).difference(water)
mall = LineString([P(42.3538,-71.0716), P(42.3492,-71.0890)]).buffer(15, cap_style=2)
# ---- what stands there already
from_far = []
for x, z, w, d, a, h in M['F']: from_far.append(translate(rotate(box(-w / 2, -d / 2, w / 2, d / 2), a, origin=(0, 0)), x, z).buffer(5))
keep = [Polygon(p).buffer(6) for p in M['H'] + M['B'] if len(p) > 2] + from_far + [box(-190, -190, 180, 190)]
LMK = [(P(42.3603,-71.0580), 75), (P(42.3600,-71.0562), 45), (P(42.3602,-71.0546), 95), (P(42.3663,-71.0544), 30), (P(42.3570,-71.0585), 30), (P(42.3662,-71.0621), 95), (P(42.3764,-71.0608), 70), (P(42.3689,-71.0632), 60), (P(42.3556,-71.0598), 36), (P(42.3527,-71.0545), 60), (P(42.3518,-71.0552), 50), (P(42.3496,-71.0774), 60), (P(42.3500,-71.0752), 45), (P(42.3592,-71.0920), 70)]
keep += [Point(*p).buffer(r) for p, r in LMK]; tree = STRtree(keep); wet = prep(water.buffer(14)); gr = prep(unary_union([green, mall]).buffer(8))
free = lambda q: not wet.intersects(q) and not gr.intersects(q) and not any(keep[i].intersects(q) for i in tree.query(q))
# ---- the neighbourhoods: outline, which way the streets run (degrees), distance of the streets, how long a block, house depth, heights, what it is built of, how full
B, brick, BR, LS, GL, WD, TR = [], 0, 0, 1, 2, 3, 4
def rows(pg, ang, st, blk, dep, h, kinds, full=.97, two=True, cut=(16, 34), gap=13):
    x0, z0, x1, z1 = pg.bounds; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; r = math.hypot(x1 - x0, z1 - z0) / 2; c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); pp = prep(pg); n0 = len(B)
    v = -r
    while v < r:
        for side in ((-1, 1) if two else (0,)):
            u = -r + rnd.random() * 20
            while u < r:
                e = u + blk * rnd.uniform(.85, 1.15); w = u
                while w < e - 8:
                    l = min(rnd.uniform(*cut), e - w); X, Z = w + l / 2, v + side * (st / 2 - gap / 2 - dep / 2 + (0 if two else 0)); x, z = cx + X * c - Z * s, cz + X * s + Z * c; w += l
                    if rnd.random() > full or not pp.contains(Point(x, z)): continue
                    q = translate(rotate(box(-l / 2, -dep / 2, l / 2, dep / 2), ang, origin=(0, 0)), x, z)
                    if free(q): B.append([round(x), round(z), round(l * 10), round(dep * 10), round(ang * 10), round(rnd.uniform(*h) * 10), rnd.choice(kinds)])
                u = e + 15
        v += st
    return len(B) - n0
N = {}
N['back bay'] = rows(poly((42.3556,-71.0736),(42.3521,-71.0706),(42.3474,-71.0873),(42.3512,-71.0902)), -17.7 + 180, 78, 170, 15, (14, 19), [0, 0, 0, 1, 4])
N['bay village'] = rows(poly((42.3521,-71.0706),(42.3515,-71.0655),(42.3468,-71.0690),(42.3474,-71.0790)), -17.7, 72, 110, 18, (15, 32), [0, 0, 1, 1])
N['fenway'] = rows(poly((42.3512,-71.0902),(42.3474,-71.0873),(42.3400,-71.0880),(42.3395,-71.1000),(42.3490,-71.1050)), -17.7, 85, 120, 20, (14, 30), [0, 0, 1, 2], cut=(26, 54))
N['south end'] = rows(poly((42.3474,-71.0790),(42.3468,-71.0690),(42.3430,-71.0640),(42.3330,-71.0780),(42.3400,-71.0870)), -47, 74, 150, 14, (13, 17), [0, 0, 0, 0, 4], cut=(20, 46))
N['beacon hill'] = rows(poly((42.3562,-71.0697),(42.3612,-71.0706),(42.3613,-71.0632),(42.3582,-71.0645),(42.3576,-71.0650)), -9, 52, 110, 13, (11, 16), [0, 0, 0, 0, 4], cut=(12, 26), gap=9)
N['west end'] = rows(poly((42.3614,-71.0705),(42.3652,-71.0690),(42.3672,-71.0640),(42.3640,-71.0600),(42.3614,-71.0630)), 25, 95, 90, 24, (18, 55), [0, 1, 1, 2], full=.6)
N['north end'] = rows(poly((42.3628,-71.0572),(42.3638,-71.0503),(42.3672,-71.0508),(42.3686,-71.0556),(42.3664,-71.0592)), 38, 46, 62, 15, (14, 19), [0, 0, 0, 1], cut=(9, 24), gap=8)
N['downtown'] = rows(poly((42.3614,-71.0632),(42.3622,-71.0565),(42.3630,-71.0520),(42.3560,-71.0498),(42.3505,-71.0555),(42.3515,-71.0655),(42.3530,-71.0640)), 12, 62, 70, 24, (16, 48), [1, 1, 0, 2], cut=(20, 42), gap=11)
N['chinatown'] = rows(poly((42.3520,-71.0650),(42.3512,-71.0560),(42.3465,-71.0600),(42.3470,-71.0680)), -8, 60, 80, 18, (12, 30), [0, 0, 1])
N['fort point'] = rows(poly((42.3528,-71.0502),(42.3490,-71.0545),(42.3440,-71.0560),(42.3445,-71.0490),(42.3500,-71.0470)), -52, 66, 95, 24, (20, 30), [0, 0, 0, 1], cut=(24, 46))
N['seaport'] = rows(poly((42.3536,-71.0478),(42.3522,-71.0424),(42.3478,-71.0345),(42.3448,-71.0400),(42.3490,-71.0480)), -52, 92, 90, 36, (45, 78), [2, 2, 2, 1], cut=(44, 66), full=.8, gap=18)
N['southie'] = rows(poly((42.3438,-71.0560),(42.3420,-71.0300),(42.3370,-71.0220),(42.3320,-71.0300),(42.3300,-71.0540)), -8, 62, 130, 12, (9, 12), [3, 3, 0, 3], cut=(34, 80), gap=10)
N['charlestown'] = rows(poly((42.3718,-71.0660),(42.3728,-71.0560),(42.3785,-71.0530),(42.3830,-71.0680),(42.3800,-71.0750)), -52, 58, 100, 12, (10, 14), [0, 3, 0, 3], cut=(26, 60), gap=10)
N['navy yard'] = rows(poly((42.3726,-71.0550),(42.3742,-71.0500),(42.3780,-71.0498),(42.3785,-71.0530)), -48, 80, 110, 22, (14, 26), [0, 0, 1], cut=(34, 80), full=.8)
N['east boston'] = rows(poly((42.3642,-71.0390),(42.3680,-71.0388),(42.3790,-71.0400),(42.3830,-71.0230),(42.3700,-71.0260),(42.3640,-71.0330)), 42, 62, 120, 12, (9, 13), [3, 3, 0], cut=(34, 80), gap=10)
N['cambridge'] = rows(poly((42.3680,-71.0770),(42.3640,-71.0792),(42.3595,-71.0890),(42.3575,-71.0960),(42.3700,-71.1080),(42.3790,-71.0900)), -30, 86, 110, 26, (14, 42), [2, 1, 0, 2], cut=(38, 74), full=.72)
N['kendall'] = rows(poly((42.3655,-71.0785),(42.3620,-71.0812),(42.3615,-71.0880),(42.3660,-71.0900)), -30, 100, 100, 34, (45, 88), [2, 2, 1], cut=(46, 60), full=.55)
print(len(B), 'rows', N)
# ---- trees: thick in the parks, in line along the streets
T, mx = [], prep(mall); g2 = green.buffer(-4); pg = prep(g2)
def tr(x, z, s=1): T.append([round(x), round(z), round(s * rnd.uniform(38, 66)), rnd.randrange(8)])
x0, z0, x1, z1 = -1000, 60, 100, 640
for _ in range(2600):
    x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
    if len(T) < 620 and pg.contains(Point(x, z)) and not (-175 < x < 165 and -185 < z < 165) and all((x - a) ** 2 + (z - b) ** 2 > 90 for a, b, *_ in T[-60:]): tr(x, z, 1.1)
for k in range(110):
    t = k / 110; a, b = P(42.3538,-71.0716), P(42.3492,-71.0890)
    for o in (-9, 0, 9): tr(a[0] + (b[0] - a[0]) * t + o * .30, a[1] + (b[1] - a[1]) * t + o * .95, 1.05)
for pk in parks[2:6]:
    bb = pk.bounds; q = prep(pk.buffer(-3)); n = int(pk.area / 260)
    for _ in range(min(n * 3, 900)):
        x, z = rnd.uniform(bb[0], bb[2]), rnd.uniform(bb[1], bb[3])
        if q.contains(Point(x, z)) and rnd.random() < .33: tr(x, z)
for b in rnd.sample(B, 900):
    a = math.radians(b[4] / 10); l = b[2] / 10; d = b[3] / 20 + 4.5; u = rnd.uniform(-l / 2, l / 2); s = rnd.choice((-1, 1)); x, z = b[0] + u * math.cos(a) - s * d * math.sin(a), b[1] + u * math.sin(a) + s * d * math.cos(a)
    if -190 < x < 180 and -190 < z < 190 or wet.contains(Point(x, z)): continue
    tr(x, z, .75)
print(len(T), 'trees')
# ---- the map: 1024 squares of 12 m
S, st = 1024, 12.0; X0 = Z0 = -S * st / 2; k = 2
def mask(g):
    im = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(im)
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.is_empty: continue
        d.polygon([((x - X0) / st * k, (z - Z0) / st * k) for x, z in q.exterior.coords], fill=255)
        for h in q.interiors: d.polygon([((x - X0) / st * k, (z - Z0) / st * k) for x, z in h.coords], fill=0)
    return im
from scipy.ndimage import distance_transform_edt as edt
w = np.array(mask(water)) > 127; sd = (edt(w) - edt(~w)) * st / k; sd = Image.fromarray(np.clip(128 + sd / 2.2, 0, 255).astype(np.uint8)).resize((S, S), Image.BOX)
G = mask(unary_union([green, mall])).resize((S, S), Image.BOX); D = Image.new('L', (S, S), 0); dd = ImageDraw.Draw(D)
for b in B: x, z = (b[0] - X0) / st, (b[1] - Z0) / st; dd.ellipse([x - 4, z - 4, x + 4, z + 4], fill=255)
D = D.filter(ImageFilter.GaussianBlur(3)); im = Image.merge('RGB', (sd, G, D)); im.save(f'{R}/public/a/x/boston_far.png'); B.sort(key=lambda b: (b[0] - 60) ** 2 + (b[1] + 40) ** 2); BB, TT = np.array(B), np.array(T)
raw = np.concatenate([np.array([len(B), len(T)], np.int16), *[BB[:, c].astype(np.int16) for c in range(7)], *[TT[:, c].astype(np.int16) for c in range(4)]]); open(f'{R}/public/a/x/boston_far.bin', 'wb').write(raw.tobytes())
print(os.path.getsize(f'{R}/public/a/x/boston_far.png'), os.path.getsize(f'{R}/public/a/x/boston_far.bin'))
if len(sys.argv) > 1:
    q = Image.fromarray(np.where(np.array(sd)[..., None] > 128, [60, 100, 140], np.where(np.array(G)[..., None] > 127, [90, 140, 70], [205, 200, 190])).astype(np.uint8)).resize((2048, 2048), Image.NEAREST); d = ImageDraw.Draw(q); pal = [(150, 70, 50), (120, 110, 95), (70, 110, 130), (190, 170, 140), (110, 60, 40)]
    f = lambda x, z: ((x - X0) / st * 2, (z - Z0) / st * 2)
    for b in B: g = translate(rotate(box(-b[2] / 20, -b[3] / 20, b[2] / 20, b[3] / 20), b[4] / 10, origin=(0, 0)), b[0], b[1]); d.polygon([f(*p) for p in g.exterior.coords], fill=pal[b[6]])
    for x, z, ww, dp, a, h in M['F']: g = translate(rotate(box(-ww / 2, -dp / 2, ww / 2, dp / 2), a, origin=(0, 0)), x, z); d.polygon([f(*p) for p in g.exterior.coords], fill=(30, 30, 40))
    for x, z, s, c in T: a, b = f(x, z); d.point((a, b), fill=(40, 150, 40))
    q.crop((380, 380, 1500, 1400)).save(sys.argv[1])
