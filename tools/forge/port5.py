"""The buildings: the head house of the elevator, the loading tower and its gallery, the harbour master's tower, and what hangs on the shed of Pier 19 (see port.py). Each in its own frame; the game knows where they stand"""
from port4 import *
def quad(t, mat, o, u, v, n, uv=((0, 0), (1, 0), (1, 1), (0, 1)), w=0.):
    """a flat piece from o along u and v, looking along n"""
    o, u, v, n = V(*o), V(*u), V(*v), V(*n); P = [o, o+u, o+u+v, o+v]; I = [(0, 1, 2), (0, 2, 3)] if np.dot(np.cross(u, v), n) > 0 else [(0, 2, 1), (0, 3, 2)]; return t.tri(mat, P, [n]*4, I, w, uv)
def sash(t, w, h, cols, rows, k, deep=.16, bar=.045, pane='P_fwin', op=True):
    """a steel window in the frame it is called in: middle of its foot at 0, looking along z. k: which window this is (who is at home, which panes are gone)"""
    quad(t, pane, (-w/2, 0, -deep), (w, 0, 0), (0, h, 0), (0, 0, 1), ((k, 0), (k+.999, 0), (k+.999, 1), (k, 1)))
    for i in range(cols+1): x = -w/2+w*i/cols; b = bar*(1.5 if i in (0, cols) else .8); t.box('P_sash', x-b/2, x+b/2, 0, h, -deep, -deep+.05, ed=0, skip='zyY')
    for j in range(rows+1): y = h*j/rows; b = bar*(1.5 if j in (0, rows) else .8); t.box('P_sash', -w/2, w/2, y-b/2, y+b/2, -deep, -deep+.045, ed=0, skip='zxX')
@asset
def hh():
    """twelve metres by thirteen, ten floors of four metres sixty. Its middle at 0, its foot at y = 0; +z the yard, -z the quay, +x the silos"""
    t = Thing(); C = 'P_hh'; X, Z, H, n = 6., 6.5, 46., 10; fh = H/n; r = np.random.default_rng(1910); k = 0
    for f in range(n): t.box(C, -X+.1, X-.1, (f+1)*fh-.30, (f+1)*fh, -Z+.1, Z-.1, ed=0, sub=99)
    for a in (-1, 1):
        for b in (-1, 1): t.box(C, *sorted((a*(X-.42), a*(X+.13))), 0, H, *sorted((b*(Z-.42), b*(Z+.13))), ed=.03, sub=5)
    for ax, sg in (('z', 1), ('z', -1), ('x', -1), ('x', 1)):
        A, B_ = (X, Z) if ax == 'z' else (Z, X); M = T(0, 0, sg*Z)@(np.eye(4) if sg > 0 else R('y', PI)) if ax == 'z' else T(sg*X, 0, 0)@R('y', sg*PI/2); w = 2*A/3
        with t.at(M):                                                              # from here on x runs along the wall and z looks out
            for i in (1, 2): x = -A+i*w; t.box(C, x-.26, x+.26, 0, H, -.30, .13, ed=.03, sub=5)
            for f in range(n):
                y = f*fh; t.box(C, -A+.40, A-.40, y+fh-.36, y+fh+.06, -.25, .085, ed=.02, sub=99)
                for i in range(3):
                    c = -A+(i+.5)*w; hw = w/2-.20; hid = ax == 'x' and sg > 0 and f < 7; k += 1
                    if f == 0 and i == 1 and not hid:                                 # a shutter, half a canopy over it, a lamp
                        t.box(C, c-hw, c+hw, 3.5, fh-.3, -.34, 0, ed=0, sub=99); [t.box(C, *sorted((c+e*1.75, c+e*hw)), 0, 3.5, -.34, 0, ed=0, sub=99) for e in (-1, 1)]; [t.box('P_shut', c-1.75, c+1.75, j*.10, j*.10+.085, -.16, -.12+(j % 2)*.006, ed=0, skip='z') for j in range(34)]; t.box('P_dark', c-1.9, c+1.9, 3.40, 3.85, -.12, .26, ed=.03); [t.box('P_haz', *sorted((c+e*1.76, c+e*1.90)), 0, 1.4, -.05, .05, ed=.01) for e in (-1, 1)]; t.slab('P_dark', [(0, 0), (1.5, -.22), (1.5, -.12), (0, .12)], 4.2, ed=0, m=T(c+2.1, 4.02, .0)@R('y', -PI/2)); [t.beam('P_dark', (c+e*2.0, 4.9, .05), (c+e*2.0, 3.92, 1.4), .05, ed=0) for e in (-1, 1)]; continue
                    if f == 0 or hid: t.box(C, c-hw, c+hw, 0, fh-.3, -.34, -.05, ed=0, sub=99); continue
                    ww = hw*2-.34; sl, hd = 1.30, 3.50; t.box(C, c-hw, c+hw, 0, sl, -.34, 0, ed=0, sub=99); t.box(C, c-hw, c+hw, hd, fh-.3, -.34, 0, ed=0, sub=99); [t.box(C, *sorted((c+e*ww/2, c+e*hw)), sl, hd, -.34, 0, ed=0, sub=99) for e in (-1, 1)]; t.box(C, c-ww/2-.10, c+ww/2+.10, y+sl-.13, y+sl, -.02, .13, ed=.015) if False else None
                    with t.at(T(c, y+sl, 0)): sash(t, ww, hd-sl, 5, 4, k); t.box(C, -ww/2-.10, ww/2+.10, -.14, .0, -.20, .12, ed=.015, sub=99)
                    with t.at(T(0, y, 0)): t.box(C, c-hw, c+hw, 0, sl-.02, -.34, 0, ed=0, sub=99); t.box(C, c-hw, c+hw, hd, fh-.3, -.34, 0, ed=0, sub=99); [t.box(C, *sorted((c+e*ww/2, c+e*hw)), sl, hd, -.34, 0, ed=0, sub=99) for e in (-1, 1)]
            if not (ax == 'x' and sg > 0): [t.pipe('P_steel', [(x, .1, .22), (x, H+.2, .22)], .065, 7) for x in (-A+.60,)]; [t.box('P_steel', -A+.50, -A+.70, j, j+.05, .0, .29, ed=0) for j in np.arange(2, H, 4.6)]
            g = 0 if ax == 'z' else 1; t.box(C, -A-.36+g*.86, A+.36-g*.86, H-.02, H+.35, -.5, .36, ed=.03, sub=99); t.box(C, -A-.30+g*.32, A+.30-g*.32, H+.35, H+1.15, -.02, .30, ed=.03, sub=99); t.box('P_steel', -A-.33+g*.27, A+.33-g*.27, H+1.14, H+1.18+g*.002, -.06, .34, ed=0, sub=99)
            if ax == 'z' or sg < 0: [(t.box('P_dark', x-.16, x+.16, 5.15, 5.35, .05, .62, ed=.03), t.box('P_sodx', x-.12, x+.12, 5.13, 5.15, .30, .58, ed=0)) for x in (-A+.05, A-.05)]
    # the way out if the lift is burning: on the side towards the cranes
    with t.at(T(-X-.16, 0, .0)):
        for f in range(1, n):
            y = f*fh; t.deck('P_rstl', 'P_grate', -1.05, 0, -3.1, 3.1, y+.06, t=.12, step=2.1); t.rail('P_rstl', [(0, y+.06, -3.08), (-1.03, y+.06, -3.08), (-1.03, y+.06, 3.08), (0, y+.06, 3.08)], h=1.0, step=1.55, toe=False, n=5, r=.018); [t.beam('P_rstl', (-.98, y-.05, z), (0, y-1.1, z), .05, ed=0) for z in (-3, 0, 3)]
            if f < n-1: e = 1 if f & 1 else -1; t.stairs('P_rstl', 'P_grate', (-.52, y+.06, -e*2.1), (-.52, y+fh+.06, e*2.1), .62, h=.9)
        t.ladder('P_rstl', (-.55, 1.9, 2.7), 2.8, (1, 0, 0), cage=False)
    # on the roof
    t.box(C, 1.8, 5.6, H+.35, H+3.2, -6.0, -2.5, ed=.03, sub=99); t.box(C, 1.65, 5.75, H+3.2, H+3.38, -6.15, -2.35, ed=.02, sub=99); t.box('P_dark', 1.76, 1.81, H+.40, H+2.5, -4.9, -3.9, ed=.01); t.box('P_coldx', 1.60, 1.80, H+2.68, H+2.78, -4.55, -4.25, ed=0); [t.box('P_galv', 2.1+i*1.2, 2.9+i*1.2, H+3.38, H+4.1, -5.4, -4.3, ed=.03) for i in range(3)]; t.beam('P_steel', (5.2, H+3.3, -2.8), (5.2, H+9.4, -2.8), .09, ed=0); [t.beam('P_steel', (4.4, H+a, -2.8), (6.0, H+a, -2.8), .035, ed=0) for a in (7.2, 8.1, 8.9)]; t.rod('P_redl', (5.2, H+9.4, -2.8), (5.2, H+9.65, -2.8), .09, 8); t.pipe('P_steel', [(1.9, H+.5, -2.4), (1.9, H+.5, 5.9), (5.6, H+.5, 5.9)], .06, 7)
    t.save(f'{OUT}/hh.hard', lods=(1, .30), dist=(1e4,), ao=2.2, floor=-.02, err=.05, more=(box_lo(X, Z, H),))
def box_lo(X, Z, H): t = Thing(); t.box('P_hh', -X, X, 0, H+1.15, -Z, Z, ed=0, sub=99); return t
def brace(t, mat, a, b, c, d, w=.09): t.beam(mat, a, c, w, ed=0); t.beam(mat, b, d, w, ed=0)
@asset
def loader():
    """where the grain goes aboard. Its middle at 0 between four legs 4.8 by 4 metres; -z the water"""
    t = Thing(); S_, X, Z = 'P_gear2', 2.4, 2.0; ys = [0, 4.3, 8.6, 12.9, 17.2]
    for x in (-X, X):
        for z in (-Z, Z): t.ibeam(S_, (x, 0, z), (x, 27, z), .34, .32, .03, .02, up=(0, 0, 1)); t.box('P_conc', x-.5, x+.5, -.1, .35, z-.5, z+.5, ed=.03); t.box('P_haz', x-.20, x+.20, .36, 1.5, z-.20, z+.20, ed=.01, skip='yY')
    for a, b in zip(ys[:-1], ys[1:]):
        for z in (-Z, Z): t.ibeam(S_, (-X, b, z), (X, b, z), .26, .16, .016, .010); brace(t, S_, (-X, a+.2, z), (X, a+.2, z), (X, b-.1, z), (-X, b-.1, z)) if a > 4 else None
        for x in (-X, X): t.ibeam(S_, (x, b, -Z), (x, b, Z), .26, .16, .016, .010); brace(t, S_, (x, a+.2, -Z), (x, a+.2, Z), (x, b-.1, Z), (x, b-.1, -Z)) if a > 4 else None
    for y in (8.6, 17.2): t.deck(S_, 'P_grate', -X-.9, X+.9, -Z-.9, Z+.9, y+.18, t=.16); q = [(-X-.85, y+.18, -Z-.85), (X+.85, y+.18, -Z-.85), (X+.85, y+.18, Z+.85), (-X-.85, y+.18, Z+.85), (-X-.85, y+.18, -Z-.85)]; t.rail('P_yelp', q, h=1.05, step=1.9, n=6)
    t.ladder('P_galv', (X+.55, .1, .8), 8.5, (-1, 0, 0)); t.ladder('P_galv', (X+.55, 8.8, -.8), 8.5, (-1, 0, 0))
    def shed(x0, x1, y0, y1, z0, z1):
        t.box('P_corr', x0, x1, y0, y1, z0, z1, ed=0, sub=99); [t.box(S_, x-.05, x+.05, y0, y1, z-.05, z+.05, ed=0) for x in (x0, x1) for z in (z0, z1)]; [t.box(S_, x0-.04, x1+.04, y-.05, y+.05, z-.06, z+.06, ed=0) for y in (y0, (y0+y1)/2, y1) for z in (z0, z1)]; [t.box(S_, x-.06, x+.06, y-.05, y+.05, z0, z1, ed=0) for y in (y0, (y0+y1)/2, y1) for x in (x0, x1)]
    shed(-3, 3, 19, 26, -2.6, 2.6); t.slab('P_corr', [(-3.35, 0), (3.35, 0), (3.35, .12), (0, .95), (-3.35, .12)], 5.9, ed=0, m=T(0, 26, -2.95)); k = 300
    for z, m in ((2.6, np.eye(4)), (-2.6, R('y', PI))):
        for x in (-1.5, 1.5):
            k += 1
            with t.at(m, T(x, 21.3, 2.62+.14)): sash(t, 1.8, 1.5, 4, 3, k, deep=.14)
    for s in (-1, 1):
        k += 1
        with t.at(R('y', s*PI/2), T(0, 21.3, 3.02+.14)): sash(t, 2.6, 1.5, 5, 3, k, deep=.14)
    # the spout: two tubes one in the other, hung on ropes, and what keeps the dust in
    a, b = V(0, 20.4, -2.4), V(0, 11.0, -12.4); d = norm(b-a); L = np.linalg.norm(b-a); t.box(S_, -.75, .75, 19.3, 21.4, -3.3, -2.4, ed=.05); t.rod('P_galv', a, a+d*L*.62, .46, 18); t.rod(S_, a+d*L*.56, b, .37, 18); [t.ring(S_, a+d*q, d, .48, .05, 20, 5) for q in (1.2, 3.4, 5.6, 8.0)]; t.lathe('P_rub', [(.38, 0), (.50, -.5), (.44, -1.0), (.54, -1.5), (.48, -2.2), (.60, -2.8)], 14, T(*b), hard=180); t.beam(S_, (0, 26.4, -2.4), (0, 27.6, -9.0), .24, ed=0); [t.rod('P_cable', (s*.1, 27.5, -8.8), a+d*(L-.4)+V(s*.35, .2, 0), .022, 5) for s in (-1, 1)]; [t.flood((x, 18.9, -2.9), (0, -1, -.55), 1.3, lamp='P_coldx') for x in (-2.2, 2.2)]; [t.flood((x, 18.9, 2.9), (0, -1, .55), 1.1, lamp='P_coldx') for x in (-2.2, 2.2)]
    t.save(f'{OUT}/loader.hard', lods=(1, .35), dist=(1e4,), ao=1.8, floor=-.02, err=.04)
@asset
def belt():
    """the gallery with the belt in it, from the tower to the head house. y = 0 its floor; z runs its length: 0 … 18"""
    t = Thing(); S_ = 'P_gear2'; t.box('P_corr', -1.8, 1.8, .15, 2.9, 0, 18, ed=0, sub=99); t.slab('P_corr', [(-2.05, 0), (2.05, 0), (2.05, .08), (0, .62), (-2.05, .08)], 18.2, ed=0, m=T(0, 2.9, -.1)); t.box('P_corr', -1.8, 1.8, .05, .15, 0, 18, ed=0, sub=99)
    for s in (-1, 1):
        for y in (-.25, 3.0): t.beam(S_, (s*1.85, y, 0), (s*1.85, y, 18), .20, ed=0)
        for i in range(7): z = i*3.; t.beam(S_, (s*1.87, -.25, z), (s*1.87, 3.0, z), .12, ed=0); i < 6 and t.beam(S_, (s*1.87, -.2, z if i & 1 else z+3), (s*1.87, 2.95, z+3 if i & 1 else z), .08, ed=0)
        for i in range(6):
            with t.at(R('y', s*PI/2), T(-s*(i*3.+1.5), 1.35, 1.83+.12)): sash(t, 1.9, .8, 4, 1, 330+i+(s > 0)*6, deep=.12)
    [t.beam(S_, (-1.85, -.25, z), (1.85, -.25, z), .14, ed=0) for z in np.arange(0, 18.1, 1.5)]; t.save(f'{OUT}/belt.hard', lods=(1,), dist=(1e4,), ao=1.5, floor=False)
@asset
def htower():
    """five metres square and twenty-two high, a room of glass on top"""
    t = Thing(); C, W = 'P_ht', 'P_wht'; H = 22.; k = 400
    t.box(C, -2.5, 2.5, 0, H, -2.5, 2.5, ed=.04, sub=5); [t.box(C, *sorted((sx*2.10, sx*2.64)), 0, H, *sorted((sz*2.10, sz*2.64)), ed=.03, sub=5) for sx in (-1, 1) for sz in (-1, 1)]; [t.box(C, -2.60, 2.60, y-.10, y+.10, -2.60, 2.60, ed=.02, sub=99) for y in np.arange(H/6, H, H/6)]; t.box(C, -2.85, 2.85, 0, .7, -2.85, 2.85, ed=.05)
    for a in range(4):
        with t.at(R('y', a*PI/2)):
            for i in range(1, 6):
                k += 1
                with t.at(T(0, i*H/6+1.25, 2.52)): t.box(C, -.75, .75, -.12, 0, -.05, .16, ed=.012); sash(t, 1.2, 1.35, 3, 3, k, deep=.0, bar=.04)
            t.slab(C, [(0, 0), (2.1, 1.1), (2.1, 1.35), (0, 1.35)], 4.6, ed=.02, m=T(2.3, H-1.35, 2.5)@R('y', -PI/2)) if True else None
            # glass all round, leaning out at the top, and a walk outside it
            t.tri('P_cabg', [(-3.55, H+1.15, 3.55), (3.55, H+1.15, 3.55), (3.95, H+3.25, 3.95), (-3.95, H+3.25, 3.95)], [(0, -.19, .98)]*4, [(0, 1, 2), (0, 2, 3)], 0, [(0, 0), (7.1, 0), (7.5, 1), (-.4, 1)]); [t.beam(W, (x*3.58, H+1.1, 3.56), (x*3.98, H+3.28, 3.97), .09, ed=0) for x in np.linspace(-1, 1, 8)]; t.box(W, -3.6, 3.6, H+.4, H+1.18, 3.42, 3.58, ed=.02); t.beam(W, (-3.7, H+2.2, 3.76), (3.7, H+2.2, 3.76), .05, ed=0)
            t.rail(W, [(-4.72, H+.4, 4.72), (4.72, H+.4, 4.72)], h=1.05, step=1.55, n=6, mid=(.33, .66)); t.flood((3.9, H-.15, 4.9), (.1, -1, .6), .9, lamp='P_sod'); t.pipe('P_steel', [(-1.9, .2, 2.72), (-1.9, H-1.6, 2.72)], .05, 6)
    t.box(C, -4.8, 4.8, H, H+.4, -4.8, 4.8, ed=.04, sub=99); t.box(W, -4.5, 4.5, H+3.25, H+3.75, -4.5, 4.5, ed=.06, sub=99); t.box('P_dark', -4.3, 4.3, H+3.75, H+3.82, -4.3, 4.3, ed=0); t.box('P_dark', -3.5, 3.5, H+3.18, H+3.24, -3.5, 3.5, ed=0); t.box('P_cabl', -1.6, 1.6, H+3.12, H+3.18, -.15, .15, ed=0); t.box('P_dark', -3.3, 3.3, H+.4, H+.5, -3.3, 3.3, ed=0); t.box('P_dark', -2.2, 2.2, H+.5, H+1.35, -2.9, -2.2, ed=.05); t.box('P_dark', -2.2, 2.2, H+.5, H+1.35, 2.2, 2.9, ed=.05); [t.box('P_cabl', x-.28, x+.28, H+1.45, H+1.80, 2.5, 2.54, ed=0) for x in (-1.5, -.6, .6, 1.5)]
    t.beam('P_steel', (0, H+3.8, 0), (0, H+11, 0), .16, ed=0); [t.beam('P_steel', (-a, H+b, 0), (a, H+b, 0), .06, ed=0) for a, b in ((1.6, 7), (1, 9))]; t.box(W, -1.7, 1.7, H+5.35, H+5.62, -.12, .12, ed=.05); t.box(W, -.25, .25, H+4.9, H+5.35, -.25, .25, ed=.05); t.rod('P_redl', (0, H+11, 0), (0, H+11.3, 0), .11, 8); [t.rod(W, (x, H+3.8, z), (x, H+q, z), .02, 5, cap=False) for x, z, q in ((3.9, 3.9, 9.5), (-3.9, 3.9, 8), (-3.9, -3.9, 9), (3.9, -3.8, 7.5))]; [t.lathe(W, [(.02, 0), (.10, .03), (.34, .20), (.46, .40)], 14, T(x, H+5.0, 2.9)@R('x', 1.1)) for x in (-2.6, 2.4)]; [t.box('P_galv', x-.5, x+.5, H+3.82, H+4.55, -3.2, -2.2, ed=.04) for x in (-2, 0, 2)]
    t.box('P_dark', -.55, .55, 0, 2.2, 2.50, 2.58, ed=.02); t.box('P_dark', -.9, .9, 2.45, 2.55, 2.5, 3.5, ed=.02); t.box('P_sod', -.14, .14, 2.40, 2.45, 2.9, 3.1, ed=0); t.save(f'{OUT}/htower.hard', lods=(1, .35), dist=(1e4,), ao=1.8, floor=-.02, err=.04)
@asset
def shedbits():
    """what hangs on the shed: forty metres by twenty-two, doors at -14, -2 and 10 along x on both long sides, and one in each end. Its middle at 0, its floor at y = 0"""
    t = Thing(); Z, X, e, rg = 11., 20., 6.2, 9.2; ds = (-11., 1., 13.)
    for s in (-1, 1):
        t.pipe('P_galv', [(-X-.4, e-.06, s*(Z+.52)), (X+.4, e-.06, s*(Z+.52))], .095, 8); [t.pipe('P_galv', [(x, e-.10, s*(Z+.50)), (x, e-.45, s*(Z+.14)), (x, .25, s*(Z+.14)), (x, .1, s*(Z+.35))], .055, 7) for x in (-X+.3, -5, 7, X-.3)]
        for a, b in ((-X, -14), (-8, -2), (4, 10), (16, X)): t.box('P_conc', a, b, 0, .95, *sorted((s*(Z+.02), s*(Z+.16))), ed=.02, sub=99)
        for c in ds:
            for q in (-3.0, 3.0): t.box('P_haz', c+q-.09, c+q+.09, 0, 4.5, *sorted((s*(Z-.10), s*(Z+.17))), ed=.01); t.lathe('P_yelb', [(.11, 0), (.11, 1.0), (.08, 1.08), (0, 1.10)], 12, T(c+q*1.16, 0, s*(Z+.75)))
            t.box('P_dark', c-3.1, c+3.1, 4.40, 5.0, *sorted((s*(Z+.08), s*(Z+.62))), ed=.05); [t.box('P_shut', c-2.95, c+2.95, 4.05+j*.10, 4.135+j*.10, *sorted((s*(Z-.02), s*(Z+.02))), ed=0) for j in range(4)]; t.pipe('P_steel', [(c, 5.55, s*(Z+.08)), (c, 5.72, s*(Z+.5)), (c, 5.60, s*(Z+1.0))], .03, 6); t.lathe('P_dark', [(.05, .16), (.10, .12), (.32, -.02), (.33, -.05)], 16, T(c, 5.50, s*(Z+1.05))); t.rod('P_sod', (c, 5.40, s*(Z+1.05)), (c, 5.52, s*(Z+1.05)), .075, 10)
        [t.box('P_galv', x-.5, x+.5, 1.3, 2.1, *sorted((s*(Z+.07), s*(Z+.30))), ed=.03) for x in (-6.5, 5.5)]; [t.pipe('P_galv', [(x, 2.1, s*(Z+.16)), (x, 5.3, s*(Z+.16)), (x+2.4, 5.3, s*(Z+.16))], .025, 5) for x in (-6.3, 5.7)]
    for x in np.arange(-16, 17, 8.): t.lathe('P_galv', [(.36, -.5), (.36, .35), (.52, .40), (.52, .75), (.20, .98), (0, 1.0)], 14, T(x, rg+.12, 0)); [t.box('P_sky', x+2.4, x+3.3, 0, .03, *sorted((s*1.2, s*9.6)), ed=0) if False else None for s in (-1, 1)]
    for s in (-1, 1):
        sl = math.atan2(rg-e, Z)
        for x in (-12, -4, 4, 12):
            with t.at(T(x, e+.16, s*Z), R('x', s*sl) if s > 0 else R('x', -sl)): t.box('P_sky', -.55, .55, .02, .05, *sorted((-s*2.0, -s*9.5)), ed=0, sub=99)
        for z in (-9, -5, 5, 9): t.box('P_conc', *sorted((s*(X+.02), s*(X+.16))), 0, .95, z-2, z+2, ed=.02) if abs(z) > 4 else None
        t.box('P_dark', *sorted((s*(X+.08), s*(X+.5))), 4.4, 4.95, -3.1, 3.1, ed=.05); [t.box('P_haz', *sorted((s*(X-.1), s*(X+.17))), 0, 4.5, z-.09, z+.09, ed=.01) for z in (-3, 3)]; [t.box('P_dark', *sorted((s*(X+.05), s*(X+.12))), 7.2+j*.16, 7.28+j*.16, -.7, .7, ed=0) for j in range(6)]
    t.save(f'{OUT}/shedbits.hard', lods=(1,), dist=(60,), ao=1.2, floor=-.02)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('hh', 'loader', 'belt', 'htower', 'shedbits'): ALL[n]()
