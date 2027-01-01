"""What runs on the rails behind the wharves, and the rails (see port.py)"""
from port import *
RAIL = [(.070, 0), (.070, .011), (.026, .025), (.0085, .040), (.0080, .118), (.018, .130), (.0345, .136), (.0345, .158), (.027, .168)]
def rail_(t, x0, x1, y, z): t.slab('P_rail', RAIL+[(-a, b) for a, b in RAIL[::-1]], x1-x0, ed=0, m=T(x0, y, z)@R('y', PI/2))
@asset
def track():
    """nine metres sixty of line along x. y = 0 is where the ballast would be if it were level: the sleepers look out of it by a hand's breadth at most"""
    def go(lo):
        t = Thing(); r = np.random.default_rng(7); P = 4.8
        for i in range(15):
            x = -P+.32+i*.64+r.uniform(-.03, .03); dy = r.uniform(-.018, .006)
            with t.at(T(x, dy, r.uniform(-.04, .04)), R('y', r.uniform(-.014, .014))):
                if lo: t.box('P_tie', -.115, .115, -.10, .035, -1.3, 1.3, ed=0, sub=9, skip='y'); continue
                t.box('P_tie', -.115, .115, -.12, .035, -1.3, 1.3, ed=.013, sub=.9, skip='y')
                for s in (-1, 1):
                    t.box('P_rail', -.098, .098, .034, .052, s*.7525-.165, s*.7525+.165, ed=.004)
                    for u, v in ((-.055, -.085), (.055, .085), (.06, -.12), (-.06, .13)): t.box('P_rail', u-.012, u+.012, .05, .074, s*.7525+v-.016, s*.7525+v+.016, ed=.005, skip='y')
        for s in (-1, 1):
            if lo: t.box('P_rail', -P, P, .05, .07, s*.7525-.07, s*.7525+.07, ed=0, sub=99); t.box('P_rail', -P, P, .07, .221, s*.7525-.033, s*.7525+.033, ed=0, sub=99); continue
            j = 1.9*s; rail_(t, -P, j-.004, .053, s*.7525); rail_(t, j+.004, P, .053, s*.7525)
            for e in (-1, 1): t.box('P_rail', j-.45, j+.45, .080, .176, *sorted((s*.7525+e*.010, s*.7525+e*.032)), ed=.006); [t.bolt('P_rail', (j+q, .128, s*.7525+e*.032), (0, 0, e), r=.017, h=.022) for q in (-.36, -.22, -.08, .08, .22, .36)]
        return t
    go(0).save(f'{OUT}/track.hard', lods=(1,), dist=(30,), ao=.35, floor=-.02, more=(go(1),))
@asset
def bumper():
    """where a line ends"""
    t = Thing()
    for s in (-1, 1): t.beam('P_yel', (-1.9, .05, s*.75), (0, 1.25, s*.55), .16, ed=.012); t.beam('P_yel', (.9, .05, s*.75), (0, 1.25, s*.55), .16, ed=.012); t.box('P_yel', -2.0, 1.0, .0, .14, s*.75-.09, s*.75+.09, ed=.01); t.lathe('P_rub', [(0, 0), (.20, 0), (.20, .10), (.14, .16), (0, .16)], 16, T(-.14, 1.05, s*.45)@R('z', PI/2), wear=0)
    t.box('P_haz', -.14, .12, .78, 1.34, -1.15, 1.15, ed=.02); t.box('P_redl', -.16, -.14, 1.42, 1.56, -.08, .08, ed=0); t.save(f'{OUT}/bumper.hard', lods=(1,), dist=(40,), ao=1.)
WH = [(0, -.02), (.10, -.02), (.112, .02), (.150, .035), (.355, .052), (.392, .004), (.474, .0), (.483, .012), (.476, .028), (.460, .040), (.455, .134), (.446, .141), (.395, .142), (.368, .086), (.16, .070), (.118, .12), (.112, .18), (0, .18)]
def truck(t, x, lo=False):
    """two axles in cast frames, springs between"""
    D, F = 'P_dark', 'P_cast'; n = 14 if lo else 30
    with t.at(T(x, 0, 0)):
        for a in (-.87, .87):
            t.rod(F, (a, .457, -.70), (a, .457, .70), .078, 8 if lo else 14, cap=False); [t.lathe('P_wheel', WH if not lo else [(0, .03), (.392, .03), (.483, .0), (.455, .04), (.455, .14), (0, .10)], n, T(a, .457, s*.685)@R('x', s*PI/2), hard=40) for s in (-1, 1)]
            if not lo: [t.box(D, a-.10*q-.05, a-.10*q+.05, .30, .62, s*.77-.05, s*.77+.05, ed=.02) for s in (-1, 1) for q in (math.copysign(4.9, a),)]
        for s in (-1, 1):
            z = s*1.0; u = dict(ed=.022) if not lo else dict(ed=0)
            for p, q, h in (((-1.10, .64), (-.50, .815), .13), ((-.50, .815), (.50, .815), .15), ((.50, .815), (1.10, .64), .13), ((-.78, .37), (-.36, .185), .12), ((-.36, .185), (.36, .185), .13), ((.36, .185), (.78, .37), .12)): t.beam(F, (*p, z), (*q, z), .15, h, up=(0, 1, 0), **u)
            for c in (-.335, .335): t.box(F, c-.055, c+.055, .19, .80, z-.085, z+.085, **u)
            for a in (-.87, .87):
                t.box(F, a-.185, a+.185, .52, .70, z-.10, z+.10, **u); t.box(F, *sorted((a-math.copysign(.20, a), a-math.copysign(.11, a))), .33, .60, z-.09, z+.09, **u); t.box(F, *sorted((a+math.copysign(.20, a), a+math.copysign(.12, a))), .44, .66, z-.09, z+.09, **u)
                if not lo: t.lathe(F, [(.105, 0), (.105, .10), (.092, .13), (.03, .135), (0, .135)], 18, T(a, .457, z+s*.0)@R('x', s*PI/2)@T(0, .03, 0)); [t.bolt('P_steel', (a+math.cos(k)*.060, .457+math.sin(k)*.060, z+s*.160), (0, 0, s), r=.016, h=.018) for k in (.5, 2.6, 4.7)]
            t.box(F, -.27, .27, .525, .735, s*.90-.02 if s > 0 else -1.11, 1.11 if s > 0 else -.88, **u)
            if lo: t.box(D, -.26, .26, .25, .53, z-.09, z+.09, ed=0)
            else:
                for c in (-.18, 0, .18): k = 13; t.lathe('P_spring', [(.072+.017*math.cos(TAU*i/2.0*1), .255+.265*i/k) for i in range(k+1)], 10, T(c, 0, z+s*.02), hard=180, wear=.3)
        t.box(F, -.20, .20, .50, .74, -.90, .90, ed=0 if lo else .03)
def under(t, L, lo, sill=(.80, 1.12)):
    D = 'P_dark'; u = dict(ed=0) if lo else dict(ed=.012); [truck(t, s*(L-2.1), lo) for s in (-1, 1)]; t.box(D, -L+.1, L-.1, *sill, -.17, .17, sub=9, **u)
    for s in (-1, 1):
        x = s*(L-2.1); t.box(D, x-.18, x+.18, .76, 1.14, -1.30, 1.30, **u)
        if lo: t.box('P_cast', *sorted((s*L, s*(L+.62))), .78, .98, -.10, .10, ed=0); continue
        t.box('P_cast', *sorted((s*(L-.2), s*(L+.42))), .80, .95, -.075, .075, ed=.02); [t.lathe('P_cast', [(0, 0), (.085, 0), (.095, .03), (.095, .25), (.085, .28), (0, .28)], 12, T(s*(L+.50), .735, q)) for q in (-.10, .05)]; t.box('P_cast', *sorted((s*(L+.36), s*(L+.60))), .76, .99, -.20, -.09, ed=.03); t.box('P_cast', *sorted((s*(L+.40), s*(L+.55))), .76, .99, .08, .17, ed=.03)
        t.pipe('P_rub', [(s*(L+.30), .84, .30), (s*(L+.42), .74, .32), (s*(L+.55), .46, .33), (s*(L+.62), .30, .32), (s*(L+.72), .28, .30)], .026, 7); t.pipe('P_steel', [(s*(L+.10), 1.02, -.15), (s*(L+.14), 1.02, -.5), (s*(L+.14), 1.02, -1.38), (s*(L+.16), .80, -1.40)], .015, 6)
        for e in (-1, 1): t.pipe('P_steel', [(s*(L-.12), 1.05, e*1.43), (s*(L-.12), .46, e*1.45), (s*(L-.52), .46, e*1.45), (s*(L-.52), 1.05, e*1.43)], .017, 6)
    if lo: return
    t.lathe(D, [(0, 0), (.16, .03), (.225, .12), (.225, 1.25), (.16, 1.34), (0, 1.37)], 18, T(.3, .66, .72)@R('z', -PI/2)); t.box(D, -.9, -.4, .55, .95, .50, .90, ed=.04); t.lathe(D, [(0, 0), (.15, 0), (.17, .05), (.17, .45), (.06, .50), (.03, .95), (0, .95)], 16, T(-1.7, .78, -.66)@R('z', -PI/2)); [t.pipe('P_steel', [(x0, .74, z), (x1, .74, z)], .018, 6) for x0, x1, z in ((-L+.4, L-.4, .30), (-3.2, .2, .62), (-.6, 3.1, -.58))]; t.beam(D, (-1.2, .72, -.9), (-1.2, .72, .5), .06, ed=.006)
def rungs(t, p, d, n, w=.42, step=.38, mat='P_steel', o=.07):
    """grab irons up a wall: p the lowest, d away from the wall"""
    d = V(*d); sd = np.cross((0, 1, 0), d); p = V(*p)
    for i in range(n): q = p+V(0, i*step, 0); t.pipe(mat, [q-sd*w/2, q-sd*w/2+d*o, q+sd*w/2+d*o, q+sd*w/2], .012, 5, wear=.5)
def handwheel(t, p, d, R_=.27):
    m = frame(V(*p), V(*d)); q = lambda x, y, z: (m@V(x, y, z, 1))[:3]; t.ring('P_steel', p, d, R_, .014, 24, 6); [t.rod('P_steel', q(0, 0, 0), q(math.cos(a)*R_, math.sin(a)*R_, 0), .010, 5, cap=False) for a in np.arange(0, TAU, TAU/5)]
    with t.at(m): t.rod('P_steel', (0, 0, .02), (0, 0, -.14), .04, 10); t.box('P_steel', -.13, .13, -.30, .16, -.24, -.12, ed=.03)
def car_box(lo):
    t = Thing(); A = 'P_a'; L, B, y0, y1 = 7.35, 1.36, 1.12, 4.20; under(t, L, lo); u = dict(ed=0, sub=99) if lo else dict(ed=.008, sub=1.2); t.box(A, -L, L, y0, y1, -B, B, **u)
    for s in (-1, 1):
        t.box(A, -L, L, y0-.16, y0+.10, *sorted((s*B, s*(B+.075))), **u); t.box(A, -L, L, y1-.10, y1+.04, *sorted((s*B, s*(B+.075))), **u)
        with t.at(T(0, y1+.03, 0), S(1, 1, s)): t.slab(A, [(0, 0), (1.44, 0), (1.44, .03), (0, .20)], 2*L, ed=0, m=T(-L, 0, 0)@R('y', PI/2)@S(-1, 1, 1))
        if lo: t.box(A, -1.72, 1.72, y0+.08, y1-.10, *sorted((s*B, s*(B+.10))), ed=0); continue
        for x in np.arange(-L+.10, L, .965):
            if abs(x) > 1.9: t.box(A, x-.075, x+.075, y0+.08, y1-.08, *sorted((s*B, s*(B+.072))), ed=.022, sub=1.5)
        for c in (-.86, .86):                                                                  # two leaves of a door, pressed in panels, and what holds them shut
            t.box(A, c-.84, c+.84, y0+.10, y1-.16, *sorted((s*(B+.02), s*(B+.095))), ed=.014, sub=1); [t.box(A, c-.72, c+.72, y-.045, y+.045, *sorted((s*(B+.09), s*(B+.135))), ed=.022) for y in np.linspace(y0+.45, y1-.55, 5)]; [t.rod('P_steel', (c+q, y0+.06, s*(B+.155)), (c+q, y1-.10, s*(B+.155)), .016, 7) for q in (-.50, .50)]; [t.box('P_steel', c+q-.05, c+q+.05, y-.05, y+.05, *sorted((s*(B+.09), s*(B+.185))), ed=.01) for q in (-.50, .50) for y in (y0+.30, 2.4, y1-.35)]; t.beam('P_steel', (c-.50, 2.02, s*(B+.18)), (c-.05, 2.02, s*(B+.19)), .035, .012, ed=.002)
        t.box('P_steel', -3.5, 3.5, y0-.03, y0+.05, *sorted((s*(B+.075), s*(B+.16))), ed=.008); t.box('P_steel', -3.5, 3.5, y1-.13, y1-.05, *sorted((s*(B+.075), s*(B+.17))), ed=.008); rungs(t, (s*(L-.38), y0+.22, s*(B+.005)), (0, 0, s), 8, o=.11); rungs(t, (-s*(L-.38), y0+.22, s*(B+.005)), (0, 0, s), 3, o=.11); rungs(t, (s*(L+.005), y0+.22, s*(B-.36)), (s, 0, 0), 8, o=.11)
    for s in (-1, 1):
        if lo: t.box(A, *sorted((s*L, s*(L+.05))), y0, y1, -B+.05, B-.05, ed=0); continue
        for i, y in enumerate(np.linspace(y0+.20, y1-.20, 11)): t.box(A, *sorted((s*(L-.02), s*(L+.060))), y-.075, y+.075, -B+.10, B-.10, ed=.055 if True else 0, sub=3)
        [t.box(A, *sorted((s*(L-.06), s*(L+.05))), y0-.05, y1+.02, *sorted((e*(B-.10), e*(B+.06))), ed=.02, sub=2) for e in (-1, 1)]; t.box(A, *sorted((s*L, s*(L+.14))), y0-.16, y0+.02, -B, B, ed=.015); t.box('P_grate', *sorted((s*(L+.02), s*(L+.42))), y0+.02, y0+.045, -.75, .75, ed=0)
    if not lo:
        handwheel(t, (L+.34, 2.55, -.75), (1, 0, 0)); [t.beam(A, (x, y1+.20, 0), (x, y1+.045, s*1.44), .07, .035, ed=.006) for x in np.arange(-L+.05, L+.1, 1.22) for s in (-1, 1)]
    return t
def sweep(t, mat, sec, xs, wear=0., cap=True):
    """a skin through outlines given as functions of x: sec(x) = [(y, z) …], the same number everywhere"""
    R_ = [np.array(sec(x)) for x in xs]; n = len(R_[0]); P = np.array([[(x, *q) for q in r] for x, r in zip(xs, R_)], float); Nn = np.zeros_like(P); a = np.gradient(P, axis=0) if len(xs) > 1 else None; b = np.zeros_like(P); b[:, 1:-1] = P[:, 2:]-P[:, :-2]; b[:, 0] = P[:, 1]-P[:, 0]; b[:, -1] = P[:, -1]-P[:, -2]; Nn = np.cross(a, b); mid = P.mean(1, keepdims=True); I = []
    f = np.sign(np.einsum('ijk,ijk->', Nn*V(0, 1, 1), P-mid)); Nn = norm(Nn*f); u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R_[len(R_)//2], axis=0), axis=1))]); U = np.array([[(x, v) for v in u] for x in xs])
    for i in range(len(xs)-1):
        for j in range(n-1): q = i*n+j; I += [(q, q+1, q+n), (q+1, q+n+1, q+n)]
    Q, I = P.reshape(-1, 3), np.array(I); c = np.cross(Q[I[:, 1]]-Q[I[:, 0]], Q[I[:, 2]]-Q[I[:, 0]]); fl = np.einsum('ij,ij->i', c, Nn.reshape(-1, 3)[I].mean(1)) < 0; I[fl] = I[fl][:, ::-1]; t.tri(mat, Q, Nn, I, wear, U.reshape(-1, 2)); return t
def car_hop(lo):
    """a covered hopper for grain: three bays underneath, round sides, hatches along the top"""
    t = Thing(); A = 'P_a'; L, E = 8.15, 1.30; u = dict(ed=0, sub=99) if lo else dict(ed=.010, sub=1.5); under(t, L, lo)
    half = [(1.98, 1.44), (2.10, 1.50), (2.45, 1.555), (2.85, 1.565), (3.25, 1.52), (3.60, 1.40), (3.90, 1.16), (4.10, .86), (4.22, .52), (4.26, .20)]; full = [(y, z) for y, z in half]+[(y, -z) for y, z in half[::-1]]
    if lo: full = full[::2]+[full[-1]]
    sweep(t, A, lambda x: full, [-L+E, 0, L-E] if lo else np.linspace(-L+E, L-E, 9))
    for s in (-1, 1):
        X = s*(L-E); h_ = half[::2]+[half[-1]] if lo else half; q = [(X, y, e*z) for y, z in h_ for e in (-1, 1)]; t.tri(A, q, [(s, 0, 0)]*len(q), [f if s < 0 else f[::-1] for i in range(len(h_)-1) for f in ((2*i, 2*i+1, 2*i+2), (2*i+1, 2*i+3, 2*i+2))]); t.box(A, -L+.05, L-.05, 1.80, 2.02, *sorted((s*1.38, s*1.50)), **u)
        t.box('P_grate' if not lo else 'P_dark', *sorted((s*(L-E), s*L)), 1.14, 1.175, -1.42, 1.42, ed=0, sub=9); t.box(A, *sorted((s*(L-.06), s*(L+.02))), .98, 1.20, -1.46, 1.46, **u); [t.beam(A, (s*(L-E+.02), 1.30, e*.95), (s*(L-E+.02), 3.4, e*.95), .09, **dict(ed=0)) for e in (-1, 1)]
        for e in (-1, 1): t.box(A, *sorted((s*(L-.08), s*L)), 1.15, 3.55, *sorted((e*1.36, e*1.44)), **u); t.beam(A, (s*(L-.04), 3.5, e*1.40), (s*(L-E), 3.62, e*1.34), .07, ed=0); t.beam(A, (s*(L-.05), 1.2, e*1.40), (s*(L-E), 2.5, e*1.42), .07, ed=0)
        if lo: continue
        for e in (-1, 1): rungs(t, (s*(L-.01), 1.35, e*1.14), (s, 0, 0), 6, .40, .37, o=.02); rungs(t, (s*(L-.34), 1.35, e*1.43), (0, 0, e), 6, .44, .37, o=.02)
        t.rail('P_steel', [(s*(L-.03), 1.17, -.85), (s*(L-.03), 1.17, .85)], h=.95, step=1.7, toe=False, n=6, r=.016); t.beam('P_steel', (s*(L-E), 1.25, 0), (s*(L-E), 4.15, 0), .02, ed=0); rungs(t, (s*(L-E+.01), 3.30, .0), (s, 0, 0), 3, .42, .34, o=.10)
    for c in (-4.35, 0, 4.35):                                                                   # the bays
        q = [(c-2.05, 1.98, 1.43), (c+2.05, 1.98, 1.43), (c+.52, .66, .44), (c-.52, .66, .44)]; pts = [V(*p) for p in q]; f = lambda a: V(a[0], a[1], -a[2]); w = [[pts[0], pts[1], pts[2], pts[3]], [f(pts[1]), f(pts[0]), f(pts[3]), f(pts[2])], [pts[1], f(pts[1]), f(pts[2]), pts[2]], [f(pts[0]), pts[0], pts[3], f(pts[3])]]
        for g in w: n = norm(np.cross(g[1]-g[0], g[2]-g[0])); n = n if np.dot(n, sum(g)/4-V(c, 1.4, 0)) > 0 else -n; i = [(0, 1, 2), (0, 2, 3)] if np.dot(np.cross(g[1]-g[0], g[2]-g[0]), n) > 0 else [(0, 2, 1), (0, 3, 2)]; t.tri(A, g, [n]*4, i)
        t.box('P_steel', c-.58, c+.58, .50, .67, -.48, .48, **u)
        if not lo: t.rod('P_steel', (c, .58, -.74), (c, .58, .74), .035, 8); [t.box('P_steel', c-.09, c+.09, .50, .66, *sorted((e*.70, e*.78)), ed=.02) for e in (-1, 1)]; [t.beam(A, (c+e*.60, 1.0, 0), (c+e*1.7, 1.9, 0), .06, ed=0) for e in (-1, 1)]
    t.box(A, -L+E+.3, L-E-.3, 4.24, 4.36, -.33, .33, **u); [t.box('P_grate' if not lo else 'P_steel', -L+.05, L-.05, 4.335, 4.365, *sorted((s*.46, s*.92)), ed=0, sub=99) for s in (-1, 1)]
    if not lo:
        for c in np.linspace(-5.1, 5.1, 5): t.box(A, c-1.0, c+1.0, 4.36, 4.43, -.37, .37, ed=.02); [t.box('P_steel', c+k-.035, c+k+.035, 4.30, 4.47, *sorted((s*.35, s*.43)), ed=.008) for k in (-.8, -.27, .27, .8) for s in (-1, 1)]
        handwheel(t, (L-.14, 2.3, -.62), (1, 0, 0)); [t.beam(A, (x, 4.12, s*.5), (x, 4.33, s*.9), .05, .03, ed=0) for x in np.linspace(-L+E, L-E, 9) for s in (-1, 1)]
    return t
def car_tank(lo):
    t = Thing(); A = 'P_a'; L, R_, y = 7.75, 1.42, 2.66; n = 20 if lo else 44; hd = [(0, 0), (.45, .035), (.82, .13), (1.10, .27), (1.30, .47), (R_, .80)]; pr = hd+[(R_, 2*L-1.2-.80)]+[(a, 2*L-1.2-b) for a, b in hd[::-1][1:]]; under(t, L, lo, (.84, 1.14)) if lo else under(t, L, lo, (.84, 1.14)); t.lathe(A, pr, n, T(-L+.60, y, 0)@R('z', -PI/2), hard=50, wear=0)
    for s in (-1, 1):
        x = s*(L-2.1); t.slab('P_dark', [(-1.18, 0), (1.18, 0), (1.25, .55), (1.02, .62), (.5, .30), (0, .22), (-.5, .30), (-1.02, .62), (-1.25, .55)], .5, ed=.02 if not lo else 0, m=T(x-.25, 1.10, 0)@R('y', PI/2)); t.box('P_dark', *sorted((s*(L-3.4), s*(L-.1))), 1.10, 1.40, -.35, .35, ed=0 if lo else .02); t.box('P_grate' if not lo else 'P_dark', *sorted((s*(L-.85), s*(L-.02))), 1.13, 1.16, -1.40, 1.40, ed=0, sub=9)
        if lo: continue
        t.ring('P_steel', (x, y, 0), (1, 0, 0), R_+.012, .020, 48, 5); t.rail('P_steel', [(s*(L-.85), 1.16, -1.36), (s*(L-.05), 1.16, -1.36), (s*(L-.05), 1.16, 1.36), (s*(L-.85), 1.16, 1.36)], h=1.0, step=1.3, toe=False, n=6, r=.016); [t.pipe('P_steel', [(-L+1.2, 1.72, e*1.36), (L-1.2, 1.72, e*1.36)], .016, 6) for e in (s,)]; [t.beam('P_steel', (k, 1.72, s*1.36), (k, 1.78, s*1.12), .03, ed=0) for k in np.linspace(-L+1.3, L-1.3, 7)]
    if lo: t.lathe(A, [(.46, 0), (.46, .55), (0, .60)], 12, T(0, y+R_-.06, 0)); return t
    [t.ring(A, (x, y, 0), (1, 0, 0), R_+.002, .007, 48, 4, wear_ := 0) if False else t.ring(A, (x, y, 0), (1, 0, 0), R_+.002, .007, 48, 4) for x in (-4.1, -2.0, 2.0, 4.1)]
    t.lathe(A, [(.50, 0), (.50, .46), (.47, .50), (.47, .56), (.30, .66), (0, .68)], 26, T(0, y+R_-.08, 0)); [t.bolt('P_steel', (math.cos(a)*.485, y+R_+.40, math.sin(a)*.485), (0, 1, 0), r=.022, h=.05) for a in np.arange(0, TAU, TAU/12)]; t.deck('P_steel', 'P_grate', -1.35, 1.35, .56, 1.26, y+R_-.10, t=.10); t.deck('P_steel', 'P_grate', -1.35, 1.35, -1.26, -.56, y+R_-.10, t=.10)
    for s in (-1, 1):
        t.rail('P_steel', [(-1.33, y+R_-.10, s*.58), (-1.33, y+R_-.10, s*1.24), (-.32, y+R_-.10, s*1.24)], h=.95, step=1.1, toe=False, n=6, r=.016); t.rail('P_steel', [(.32, y+R_-.10, s*1.24), (1.33, y+R_-.10, s*1.24), (1.33, y+R_-.10, s*.58)], h=.95, step=1.1, toe=False, n=6, r=.016); [t.beam('P_steel', (x, y+R_-.18, s*1.20), (x, y+.55, s*1.33), .05, ed=0) for x in (-1.2, 1.2)]
        q = [(1.02, s*1.38), (1.9, s*1.52), (3.2, s*1.50), (4.02, s*1.28)]; [t.pipe('P_steel', [(x, a, b) for a, b in q], .020, 6) for x in (-.24, .24)]; zz = lambda h: np.interp(h, [a for a, _ in q], [b for _, b in q]); [t.rod('P_steel', (-.24, h, zz(h)), (.24, h, zz(h)), .013, 6, cap=False) for h in np.arange(1.15, 4.0, .33)]
    t.lathe('P_steel', [(0, 0), (.14, 0), (.14, .05), (.09, .07), (.09, .42), (.12, .44)], 14, T(.9, .78, 0)); handwheel(t, (L-.10, 2.05, -.95), (1, 0, 0), .24); return t
def carsave(n, f): f(0).save(f'{OUT}/{n}.hard', lods=(1, .36), dist=(22, 60), ao=1.5, err=.03, more=(f(1),))
@asset
def wag_box(): carsave('wag_box', car_box)
@asset
def wag_hop(): carsave('wag_hop', car_hop)
@asset
def wag_tank(): carsave('wag_tank', car_tank)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('track', 'bumper', 'wag_box', 'wag_hop', 'wag_tank'): ALL[n]()
