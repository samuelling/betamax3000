"""The ship, and how one gets aboard (see port.py). Her own frame: x fore and aft, the bow at +x; y = 0 the water; z = 0 down the middle, +z towards the quay"""
from port3 import *
L, B = 74., 11.6; hi = lambda x: 11.+max(0., x-44)*.13+(2.3 if x > 53.9 else 0)
def half(x, y):
    """half her breadth"""
    bw = 1-max(0, (x-24)/48.5)**1.85; bd = 1-max(0, (x-40)/35.5)**2.5; k = min(1, max(0, y)/max(8., hi(x)-1))**1.35; f = bw+(bd-bw)*k if x > 24 else 1
    if x < -48: q = (-48-x)/26; f = 1-.10*q*q-.34*q**2.2*(1-min(1, max(0, y+1)/6.5))**1.2
    if y < 0: f *= 1+y*.02
    return B*max(.018, f)
def rake(x, y): return (x-40)*.13*max(0, y)/11 if x > 40 else -(-66-x)*.10*max(0, y)/11 if x < -66 else 0
def hull(t, lo):
    xs = np.concatenate([np.linspace(-74, -48, 8 if lo else 15), np.linspace(-40, 20, 4 if lo else 8), np.linspace(26, 53.9, 7 if lo else 15), np.linspace(54, 74, 9 if lo else 21)]); ys = [-2, 0, 1.02, 3, 5, 7, 9, 10.2, 1e9] if not lo else [-2, 1.02, 5, 9, 1e9]
    for s in (-1, 1):
        P = np.array([[(x+rake(x, min(y, hi(x))), min(y, hi(x)), s*half(x, min(y, hi(x)))) for y in ys] for x in xs]); a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); N = norm(np.cross(a, b)*s*-1); N = N*np.sign(N[..., 2:3]*s+1e-9) if False else N; n = len(ys); I = [f for i in range(len(xs)-1) for j in range(n-1) for q in (i*n+j,) for f in ((q, q+1, q+n), (q+1, q+n+1, q+n))]; Q, M, I = P.reshape(-1, 3), N.reshape(-1, 3), np.array(I); k = np.sign((M[:, 2]*s).sum()); M = M*k; c = np.cross(Q[I[:, 1]]-Q[I[:, 0]], Q[I[:, 2]]-Q[I[:, 0]]); fl = np.einsum('ij,ij->i', c, M[I].mean(1)) < 0; I[fl] = I[fl][:, ::-1]; t.tri('P_hull', Q, M, I)
        top = [(x+rake(x, hi(x)), hi(x), s*half(x, hi(x))) for x in xs]; [t.pipe('P_hull', p, .07, 6) for p in ([q for q in top if q[0] < 53.95], [q for q in top if q[0] >= 54])]
        if not lo: t.pipe('P_hull', [(x+rake(x, 8.4), 8.4, s*(half(x, 8.4)+.02)) for x in np.linspace(-72, 44, 30)], .13, 8); t.pipe('P_hull', [(x, 9.9, s*(half(x, 9.9)+.01)) for x in np.linspace(-72, 50, 30)], .05, 6)
    ww = [half(-74, y) for y in ys[:-1]]+[half(-74, 11)]; yy = ys[:-1]+[11.]; q = [(-74+rake(-74, y), y, e*w) for y, w in zip(yy, ww) for e in (-1, 1)]; t.tri('P_hull', q, [(-1, 0, 0)]*len(q), [f for i in range(len(yy)-1) for f in ((2*i, 2*i+1, 2*i+2), (2*i+1, 2*i+3, 2*i+2))])
    for x0, x1, y in ((-74, 54, 9.9), (54, 74, 12.2)):                                            # the decks
        X = np.linspace(x0, x1, 12 if y > 10 else 24); q = [(x, y, e*(half(x, y)-.02)) for x in X for e in (-1, 1)]; t.tri('P_deck', q, [(0, 1, 0)]*len(q), [f for i in range(len(X)-1) for f in ((2*i, 2*i+1, 2*i+2), (2*i+1, 2*i+3, 2*i+2))])
    t.tri('P_hull', [(54, 9.9, -half(54, 10)), (54, 9.9, half(54, 10)), (54, 12.2, half(54, 12)), (54, 12.2, -half(54, 12))], [(-1, 0, 0)]*4, [(0, 1, 2), (0, 2, 3)])
def anchor(t, x, s):
    y = 8.6; z = s*(half(x, y)+.10); d = norm(V(half(x-1, y)-half(x+1, y), 0, 2*s)*V(1, 1, 1)); 
    with t.at(frame(V(x+rake(x, y), y, z), V(d[0]*1.0, -.35, d[2]))): t.lathe('P_hull', [(.95, -.5), (1.05, -.1), (.95, .05), (.62, .02), (.55, -.5)], 20, R('x', PI/2), wear=.4); t.box('P_dark', -.56, .56, -.56, .56, -.52, -.50, ed=0); t.box('P_cast', -.17, .17, -1.6, .5, -.05, .22, ed=.05); t.box('P_cast', -.95, .95, -2.0, -1.55, -.10, .25, ed=.08); [t.slab('P_cast', [(0, 0), (.42, .05), (.20, 1.35), (.06, 1.35)], .16, ed=.03, m=T(e*.62-.2, -1.75, .05)) for e in (-1, 1)]
def winch(t, x, y, z): t.box('P_dark', x-.9, x+.9, y, y+.18, z-1.5, z+1.5, ed=.02); [t.lathe('P_gear', [(0, 0), (.58, 0), (.58, .06), (.26, .08), (.26, 1.02), (.58, 1.04), (.58, 1.10), (0, 1.10)], 18, T(x, y+.72, z+q)@R('x', PI/2), hard=30) for q in (-1.25, .15)]; t.lathe('P_rope', [(.27, .1), (.44, .12), (.44, .98), (.27, 1.0)], 16, T(x, y+.72, z-1.25)@R('x', PI/2)); t.box('P_gear', x-.35, x+.35, y+.2, y+1.15, z-.14, z+.14, ed=.05); t.box('P_gear', x-.95, x-.45, y+.2, y+.8, z-.5, z+.4, ed=.05)
def house(t, lo):
    A, Dk, W = 'P_wht', 'P_deck', 'P_win'; r = np.random.default_rng(12); u = dict(ed=0, sub=99) if lo else dict(ed=.03, sub=2.4); D = [(-66, -48, 10, 14.2, 10.4), (-65, -49, 14.2, 17.4, 9.4), (-64, -50, 17.4, 20.6, 8.4), (-63, -50, 20.6, 23.8, 7.6)]
    def win(x, y, z, n, w=.55, h=.72):
        """a window in a wall: its frame, and somebody at home or not; n which way it looks"""
        k = r.random(); m = 'P_win' if k < .45 else 'P_cold2' if k < .55 else 'P_glass'; f = frame(V(x, y, z), V(*n))
        with t.at(f): t.box(m, -w/2, w/2, -h/2, h/2, .0, .012, ed=0, skip='xXyYz')
        if not lo:
            with t.at(f): [t.box(A, e*(w/2+.02)-.03, e*(w/2+.02)+.03, -h/2-.05, h/2+.05, 0, .05, ed=.01) for e in (-1, 1)]; [t.box(A, -w/2-.05, w/2+.05, e*(h/2+.02)-.03, e*(h/2+.02)+.03, 0, .05, ed=.01) for e in (-1, 1)]
    for i, (x0, x1, y0, y1, z) in enumerate(D):
        t.box(A, x0, x1, y0, y1, -z, z, **u); o = 1.35; t.box(Dk, x0-o*.6, x1+(.9 if i else .5), y1-.06, y1+.06, -z-o, z+o, **(dict(ed=0, sub=99) if lo else dict(ed=.02, sub=4)))
        e1 = [(x1+(.9 if i else .5)-.06, y1+.06, -z-o+.06), (x1+(.9 if i else .5)-.06, y1+.06, z+o-.06), (x0-o*.6+.06, y1+.06, z+o-.06), (x0-o*.6+.06, y1+.06, -z-o+.06)]
        if not lo: t.rail(A, e1+[e1[0]], h=1.08, step=1.6, toe=False, n=5, r=.020, mid=(.33, .66))
        for s in (-1, 1):
            for x in np.arange(x0+1.2, x1-.6, 1.9): win(x, y0+1.95, s*(z+.001), (0, 0, s))
            if not lo:
                x = x0+2.2; t.box(A, x-.45, x+.45, y0+.12, y0+2.1, *sorted((s*z, s*(z+.05))), ed=.05); t.box('P_dark', x+.28, x+.34, y0+1.0, y0+1.2, *sorted((s*(z+.05), s*(z+.10))), ed=.01); t.box('P_cold', x-.14, x+.14, y0+2.35, y0+2.47, *sorted((s*z, s*(z+.16))), ed=.02)
                if i < 3: a, b = (x0+4.5, y0+.06, s*(z+.72)), (x0+9.2, y1+.06, s*(z+.72)); t.stairs(A, 'P_grate', a, b, .7) if i else None
                [t.pipe(A, [(x1-.5-q, y0, s*(z+.07)), (x1-.5-q, y1, s*(z+.07))], .05, 6) for q in (0, .22)]; t.box('P_red', x0+5.2, x0+5.6, y0+.9, y0+1.6, *sorted((s*z, s*(z+.16))), ed=.02); t.ring('P_orange', (x0+6.6, y0+1.3, s*(z+.06)), (0, 0, 1), .33, .07, 18, 6)
        for q in np.arange(-z+1.1, z-.6, 1.9): win(x1+.001, y0+2.0, q, (1, 0, 0), .62, .78)
    # the bridge: wings out to the sides of the ship, windows leaning outwards all the way along
    t.box(A, -61, -50.6, 23.8, 25.0, -7.8, 7.8, **u); t.box(A, -60.5, -51.0, 26.55, 27.3, -7.8, 7.8, **u); t.box(Dk, -61.4, -49.9, 27.3, 27.42, -8.6, 8.6, **u); t.box(A, -60.5, -60.3, 25, 26.6, -7.8, 7.8, ed=0); [t.box(A, -60.5, -56, 25, 26.6, *sorted((s*7.6, s*7.8)), ed=0) for s in (-1, 1)]
    for q in np.linspace(-7.3, 7.3, 11): t.beam(A, (-50.75, 24.98, q), (-50.45, 26.6, q), .10, ed=0)
    for s in (-1, 1): [t.beam(A, (x, 24.98, s*7.72), (x, 26.6, s*7.82), .10, ed=0) for x in np.linspace(-56, -50.9, 4)]; t.tri('P_brg', [(-56, 25, s*7.66), (-50.8, 25, s*7.66), (-50.6, 26.56, s*7.72), (-56, 26.56, s*7.72)], [(0, 0, s)]*4, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)])
    t.tri('P_brg', [(-50.80, 25, -7.7), (-50.80, 25, 7.7), (-50.55, 26.56, 7.7), (-50.55, 26.56, -7.7)], [(1, 0, 0)]*4, [(0, 2, 1), (0, 3, 2)])
    for s in (-1, 1):
        t.box(Dk, -57.5, -51.2, 23.70, 23.82, *sorted((s*7.6, s*11.9)), **(u if lo else dict(ed=.02))); t.box(A, -51.35, -51.2, 23.8, 24.95, *sorted((s*7.6, s*11.9)), **(u if lo else dict(ed=.02))); t.box(A, -57.5, -57.35, 23.8, 24.95, *sorted((s*7.6, s*11.9)), **(u if lo else dict(ed=.02))); t.box(A, -57.5, -51.2, 23.8, 24.95, *sorted((s*11.78, s*11.9)), **(u if lo else dict(ed=.02))); [t.beam(A, (x, 23.7, s*11.4), (x, 20.9, s*7.7), .16, ed=0) for x in (-56.8, -51.9)]; t.box('P_red' if s > 0 else 'P_green', -53.1, -52.5, 25.1, 25.4, *sorted((s*11.9, s*12.05)), ed=0)
        # a boat in its davits
        bx, by, bz = -58.5, 16.3, s*11.55; n = 8 if lo else 18; xs = np.linspace(-3.9, 3.9, 9 if lo else 19); f = lambda x: math.sqrt(max(.02, 1-(abs(x)/3.95)**2.6)); sec = lambda x: [(1.15*math.sin(a)*(f(x) if a > 0 else f(x)**.6)*(1.0 if a > 0 else .95), 1.28*f(x)*math.cos(a)) for a in np.linspace(-PI/2, 1.5*PI, n)]
        with t.at(T(bx, by, bz)): sweep(t, 'P_orange', sec, xs); t.box('P_orange', -3.0, -1.5, .75, 1.65, -.55, .55, ed=0 if lo else .18); [t.box('P_glass', -2.95+q, -2.55+q, 1.15, 1.45, *sorted((e*.55, e*.56)), ed=0) for q in (.1, .75) for e in (-1, 1)]; t.pipe('P_wht', [(x, -.02, 1.30*f(x)*e) for e in (1,) for x in np.linspace(-3.7, 3.7, 12)], .05, 5); t.pipe('P_wht', [(x, -.02, -1.30*f(x)) for x in np.linspace(-3.7, 3.7, 12)], .05, 5)
        for q in (-3.1, 3.1): t.pipe(A, [(bx+q, 14.3, s*10.3), (bx+q, 17.6, s*9.95), (bx+q, 18.9, s*10.5), (bx+q, 19.1, s*11.55)], .15, 6 if lo else 10); t.rod('P_cable', (bx+q, 19.0, s*11.55), (bx+q, 17.1, s*11.55), .03, 5)
    # funnel, masts, what hangs on them
    t.slab('P_fun', [(-2.6, -2.2), (2.0, -2.2), (2.6, -1.5), (2.6, 1.5), (2.0, 2.2), (-2.6, 2.2)], 11.2, ed=0 if lo else .10, m=T(-67.6, 14.2, 0)@R('x', -PI/2)); t.slab('P_dark', [(-2.7, -2.3), (2.1, -2.3), (2.7, -1.6), (2.7, 1.6), (2.1, 2.3), (-2.7, 2.3)], .5, ed=0, m=T(-67.6, 25.2, 0)@R('x', -PI/2)); [t.pipe('P_dark', [(-67.6+a, 25.4, b), (-67.6+a, 27.0, b), (-68.1+a, 27.4, b)], q, 6 if lo else 12) for a, b, q in ((-.9, .6, .34), (-.9, -.7, .34), (.5, 0, .45), (1.4, .9, .15), (1.4, -.9, .15))]
    if not lo: [t.box('P_dark', -69.2+i*.0, -66.6, 17+i*.24, 17.10+i*.24, *sorted((s*2.2, s*2.24)), ed=0) for s in (-1, 1) for i in range(12)]; t.ladder('P_wht', (-65.0, 14.3, 1.0), 10.8, (-1, 0, 0), cage=False)
    t.beam(A, (-56, 27.4, 0), (-56, 38.5, 0), .42, ed=0 if lo else .03); [t.beam(A, (-58.2, 27.4, s*1.5), (-56, 34, 0), .18, ed=0) for s in (-1, 1)]; t.beam(A, (-56, 35.6, -3.4), (-56, 35.6, 3.4), .16, ed=0); t.box(Dk, -57.2, -54.2, 31.6, 31.7, -1.3, 1.3, ed=0); t.box(A, -55.1, -54.7, 31.7, 32.3, -.2, .2, ed=.02); t.box(A, -55.05, -54.75, 32.3, 32.55, -1.9, 1.9, ed=.06); t.box(A, -56.1, -55.9, 36.8, 37.0, -1.1, 1.1, ed=0); t.rod('P_redl', (-56, 38.5, 0), (-56, 38.8, 0), .12, 8)
    for x, z, q in ((-58.9, -5.4, .9), (-58.9, 5.2, .55), (-52.8, 6.6, .42)): t.lathe(A, [(q*.45, 0), (q*.45, q*.5)]+[(q*math.cos(a), q*(1.3+math.sin(a))) for a in np.linspace(-.7, PI/2, 4 if lo else 9)], 10 if lo else 20, T(x, 27.4, z), hard=60)
    if not lo:
        t.rail(A, [(-61.3, 27.42, -8.5), (-50.0, 27.42, -8.5), (-50.0, 27.42, 8.5), (-61.3, 27.42, 8.5), (-61.3, 27.42, -8.5)], h=1.0, step=1.6, toe=False, n=5, r=.02); [t.rod(A, (-56+a, 35.6, b), (-56+a, 35.6+c, b), .02, 5, cap=False) for a, b, c in ((0, -3.2, 3.4), (0, 3.2, 2.8), (0, 2.1, 1.6), (0, -2, 1.9))]; [t.pipe('P_cable', [(-56, 38.3, 0), (-50.2, 28.6, s*8.3)], .012, 4) for s in (-1, 1)]
    for s in (-1, 1): [t.flood((x, 23.55, s*q), (1, -.45, 0), 1.25) if not lo else t.box('P_cold', x+.1, x+.14, 23.4, 23.7, s*q-.3, s*q+.3, ed=0) for x, q in ((-49.0, 3.0), (-49.0, 6.6))]; t.flood((-52, 23.5, s*11.6), (.2, -1, s*.35), 1.2) if not lo else None
def cargo(t, lo):
    """hatches with their stiffeners, and the bridges between the bays from which the boxes are lashed"""
    G = 'P_gear'
    for b in range(6):
        x = -38+b*13.2; t.box('P_deck', x-6.25, x+6.25, 9.9, 11.55, -9.5, 9.5, ed=0 if lo else .05, sub=99 if lo else 5)
        if not lo: [t.slab('P_deck', [(0, 0), (.42, 0), (.10, 1.55), (0, 1.55)], .03, ed=0, m=T(x+q, 9.9, s*9.5)@S(1, 1, s)@R('y', -PI/2)) for s in (-1, 1) for q in np.linspace(-5.9, 5.9, 11)]; [t.box('P_cast', x+q-.14, x+q+.14, 11.2, 11.5, *sorted((s*9.5, s*9.62)), ed=.02) for s in (-1, 1) for q in np.linspace(-5, 5, 5)]
    for b in range(7):
        x = -44.6+b*13.2
        for z in np.linspace(-8.9, 8.9, 5 if lo else 8): [t.beam(G, (x+e*.30, 9.9, z), (x+e*.30, 17.0, z), .13, ed=0) for e in ((-1, 1) if not lo else (0,))]
        for y in (14.25, 17.0):
            t.box('P_grate' if not lo else G, x-.34, x+.34, y-.03, y, -9.6, 9.6, ed=0, sub=99); [t.box(G, x+e*.34-.02, x+e*.34+.02, y-.16, y+.01, -9.6, 9.6, ed=0, sub=99) for e in (-1, 1)]
            if not lo: [t.rail(G, [(x+e*.33, y, -9.5), (x+e*.33, y, 9.5)], h=1.0, step=2.4, toe=False, n=5, r=.018) for e in (-1, 1)]
        if not lo: [t.beam(G, (x, 10.1, a), (x, 14.1, a+2.4), .07, ed=0) for a in (-8.9, 6.4)]; t.ladder(G, (x, 9.95, 9.72), 7.0, (0, 0, -1), cage=False)
        if not lo and b % 2 == 0: [t.flood((x, 17.55, e*9.3), (0, -1, e*.55), 1.0) for e in (-1, 1)]
def vessel(lo):
    t = Thing(); hull(t, lo); house(t, lo); cargo(t, lo); [anchor(t, 63.5, s) for s in (-1, 1)]; t.beam('P_gear', (59, 12.2, 0), (59, 26.5, 0), .55, ed=0 if lo else .03); t.beam('P_gear', (59, 22.4, -2.2), (59, 22.4, 2.2), .2, ed=0); t.rod('P_cold', (59, 26.6, 0), (59, 26.9, 0), .10, 8)
    if lo: return t
    winch(t, 64.5, 12.2, -3.4); winch(t, 64.5, 12.2, 3.0); winch(t, -71.2, 9.9, 5.5); winch(t, -71.2, 9.9, -5.5); t.ladder('P_gear', (58.5, 12.2, 0), 13, (1, 0, 0), cage=False)
    for s in (-1, 1):
        for x0, x1 in ((-47, -2), (-2, 53.5)): X = np.linspace(x0, x1, 16); t.rail('P_gear', [(x, 11.0+max(0, x-44)*.13, s*(half(x, 11)-.10)) for x in X], h=1.05, step=3.6, toe=False, n=5, r=.022, mid=(.33, .66))
        for x in (-70, -64, 50, 57.5, 66): y = hi(x); z = s*(half(x, y)-.45); [t.lathe('P_dark', [(.24, 0), (.24, .08), (.17, .12), (.17, .62), (.23, .68), (.20, .80), (0, .82)], 14, T(x+q, y-(1.1 if x < 54 else 1.1), z-s*.5)) for q in (-.45, .45)]; t.ring('P_dark', (x+rake(x, y), y-.55, s*(half(x, y))), (0, 0, 1), .30, .075, 18, 6)
        for x in np.arange(-69, 50, 9.3): t.rod('P_dark', (x, 7.2, s*(half(x, 7.2)-.05)), (x, 7.2, s*(half(x, 7.2)+.10)), .11, 10)
    return t
@asset
def ship(): vessel(0).save(f'{OUT}/ship.hard', lods=(1, .34), dist=(1e4,), ao=5., floor=False, rays=48, err=.06, more=(vessel(1),))
@asset
def gangway():
    """from the quay up to her deck: it stands where the old one stood"""
    t = Thing(); a, b = V(7, 3.35, 1.3), V(-7.2, 10.75, -1.55); t.stairs('P_galv', 'P_grate', a, b, .95); t.box('P_galv', 6.7, 8.4, 3.25, 3.37, .7, 1.9, ed=.02); [t.lathe('P_rub', [(0, -.07), (.16, -.07), (.16, .07), (0, .07)], 14, T(8.2, 3.42, z)@R('x', PI/2)) for z in (.62, 1.98)]; t.deck('P_galv', 'P_grate', -8.6, -7.1, -2.3, -.9, 10.75, t=.14); t.rail('P_galv', [(-8.55, 10.75, -.95), (-7.9, 10.75, -.95)], h=1.05, step=1, n=6); f = norm(b-a); n = 24
    for s in (-1, 1): sd = norm(np.cross((0, 1, 0), V(f[0], 0, f[2])))*s*.50; [t.pipe('P_rope', [a+(b-a)*i/n+sd+V(0, .05, 0), a+(b-a)*min(1, (i+.7)/n)+sd+V(0, 1.0, 0)], .008, 3, cap=False) for i in range(n)]; [t.pipe('P_rope', [a+(b-a)*i/n+sd+V(0, 1., 0), a+(b-a)*min(1, (i+.7)/n)+sd+V(0, .05, 0)], .008, 3, cap=False) for i in range(n)]
    t.save(f'{OUT}/gangway.hard', lods=(1, .35), dist=(40,), ao=1.)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('ship', 'gangway'): ALL[n]()
