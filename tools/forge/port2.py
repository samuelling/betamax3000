"""Boxes, masts, machines and everything small (see port.py)"""
from port import *
def corr(t, mat, x0, x1, y0, y1, z, out, depth=.036, pitch=.278, dent=None, ax='x', e=0.):
    """a wall of folded sheet: out: which way is outside. dent(u, v) metres inwards"""
    n = max(1, round((x1-x0)/pitch)); p = (x1-x0)/n; U = []
    for i in range(n): a = x0+i*p; U += [(a, 0), (a+p*.245, 0), (a+p*.5, 1), (a+p*.755, 1)]
    U.append((x1, 0)); ys = np.linspace(y0, y1, 6 if dent else 2); P, N, I, W = [], [], [], []
    for i in range(len(U)-1):
        (a, da), (b, db) = U[i], U[i+1]; d = norm(V(b-a, (db-da)*depth)); nn = V(d[1], 0, 1.*d[0])*V(1, 1, out) if True else 0; nn = V(d[1], 0, out*d[0]); o = len(P); w = .5 if da != db else 0
        for y in ys:
            for u, q in ((a, da), (b, db)): k = dent(u, y) if dent else 0; P.append((u, y, z-out*(q*depth+k))); N.append(nn); W.append(w)
        for j in range(len(ys)-1): q = o+j*2; I += [(q, q+1, q+2), (q+1, q+3, q+2)]
    P, N, I = np.array(P), np.array(N), np.array(I); c = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); f = np.einsum('ij,ij->i', c, N[I].mean(1)) < 0; I[f] = I[f][:, ::-1]
    if dent:                                                                                       # a wall that has been run into leans a little where it has
        s_ = .02; g = np.array([((dent(p_[0]+s_, p_[1])-dent(p_[0]-s_, p_[1]))/(2*s_), (dent(p_[0], p_[1]+s_)-dent(p_[0], p_[1]-s_))/(2*s_)) for p_ in P]); N = norm(N+np.stack([g[:, 0], g[:, 1], np.zeros(len(P))], 1))
    return t.tri(mat, P, N, I, W)
def boxc_(seed, lo=False):
    """a forty-foot container, its doors at +x"""
    t = Thing(); A = 'P_box'; rr = np.random.default_rng(seed); L, H, B = 6.096, 2.591, 1.219
    if lo:
        u = dict(ed=0, sub=99); t.box(A, -L+.05, L-.05, .12, H-.03, -B+.03, B-.03, **u); [t.box(A, x-.09, x+.09, 0, H, z-.08, z+.08, **u) for x in (-L+.09, L-.09) for z in (-B+.08, B-.08)]; [t.box(A, -L, L, y, y+h, z-.03, z+.03, **u) for z in (-B+.03, B-.03) for y, h in ((.02, .15), (H-.07, .06))]; [t.rod('P_steel', (L+.02, .12, z), (L+.02, H-.1, z), .02, 4, cap=False) for z in (-.86, -.34, .34, .86)]
        for m in t.g.values():
            for c in m: c[2][:, 0] = 1
        return t
    hits = [(rr.uniform(-5, 5), rr.uniform(.5, 2.1), rr.uniform(.25, .9), rr.uniform(.012, .05)) for _ in range(5)]
    dent = lambda s: (lambda u, y: sum(k*math.exp(-((u-a)/r)**2-((y-b)/(r*.8))**2) for a, b, r, k in hits[s::2])*min(1, max(0, (y-.25)*4))*min(1, max(0, (2.45-y)*4)))
    for s in (-1, 1):
        corr(t, A, -L+.19, L-.19, .17, H-.06, s*(B-.018), s, dent=dent(0 if s > 0 else 1)); t.box(A, -L+.17, L-.17, .02, .172, s*(B-.05)-.045, s*(B-.05)+.045, ed=.008, sub=3); t.box(A, -L+.17, L-.17, H-.075, H-.012, s*(B-.045)-.032, s*(B-.045)+.032, ed=.007, sub=3)
        for x in (-1.0, 1.0): t.box('P_dark', x-.18, x+.18, .035, .145, *sorted((s*(B-.004), s*(B+.0015))), ed=0)
        for x in (-L+.085, L-.085): t.box(A, x-.075, x+.075, .11, H-.11, *sorted((s*(B-.14), s*(B-.004))), ed=.010, sub=1.3)
        for x in (-L+.089, L-.089):
            for y in (.059, H-.059): 
                t.box(A, x-.0895, x+.0895, y-.0595, y+.0595, *sorted((s*(B-.162), s*(B+.002))), ed=.006); t.lathe('P_dark', [(0, 0), (.030, 0)], 12, T(x, y, s*(B+.0035))@R('x', s*PI/2)@S(1.25, 1, 1)); t.lathe('P_dark', [(0, 0), (.030, 0)], 12, T(math.copysign(L+.0015, x), y, s*(B-.08))@R('z', -math.copysign(PI/2, x))@S(1, 1, 1.25))
    n = 40; p = (2*L-.5)/n; P, N, I = [], [], []
    for i in range(n):
        a = -L+.25+i*p
        for u0, h0, u1, h1 in ((0, 0, .2, 0), (.2, 0, .4, .02), (.4, .02, .8, .02), (.8, .02, 1, 0)): o = len(P); nn = norm(V(-(h1-h0), (u1-u0)*p, 0)); P += [(a+u0*p, H-.045+h0, -B+.05), (a+u1*p, H-.045+h1, -B+.05), (a+u1*p, H-.045+h1, B-.05), (a+u0*p, H-.045+h0, B-.05)]; N += [nn]*4; I += [(o, o+2, o+1), (o, o+3, o+2)]
    t.tri(A, P, N, I); [t.box(A, *sorted((s*(L-.25), s*(L-.01))), H-.05, H-.018, -B+.06, B-.06, ed=.004, sub=9) for s in (-1, 1)]; t.box('P_dark', -L+.1, L-.1, .10, .13, -B+.06, B-.06, ed=0, sub=99)
    with t.at(R('y', PI/2)): corr(t, A, -B+.15, B-.15, .17, H-.12, -L+.018, -1, .042, .25)                                      # the front
    t.box(A, -L+.004, -L+.07, .02, .18, -B+.16, B-.16, ed=.008); t.box(A, -L+.004, -L+.07, H-.13, H-.02, -B+.16, B-.16, ed=.008); t.box(A, L-.10, L-.004, .02, .135, -B+.16, B-.16, ed=.008); t.box(A, L-.10, L-.004, H-.125, H-.02, -B+.16, B-.16, ed=.008)
    for s in (-1, 1):                                                                                # two leaves, folded flat, and a rubber all round each
        z0, z1 = sorted((s*.012, s*(B-.155))); y0, y1 = .15, H-.14; [t.box('P_rub', L-.065, L-.020, y0-.008, y1+.008, *q, ed=.004, sub=9) for q in ((z0-.010, z0+.008), (z1-.008, z1+.010))]; [t.box('P_rub', L-.065, L-.020, *q, z0, z1, ed=.004, sub=9) for q in ((y0-.010, y0+.014), (y1-.014, y1+.010))]; [t.box(A, L-.075, L-.012, y0+.012, y1-.012, *q, ed=.006, sub=9) for q in ((z0+.006, z0+.066), (z1-.066, z1-.006))]; [t.box(A, L-.075, L-.012, *q, z0+.05, z1-.05, ed=.006, sub=9) for q in ((y0+.012, y0+.072), (y1-.072, y1-.012))]
        ys = np.linspace(y0+.07, y1-.07, 11); pr = [(ys[0], 0)]
        for i in range(5): a, b = ys[2*i], ys[2*i+2]; w = b-a; pr += [(a+w*.16, 0), (a+w*.30, 1), (a+w*.86, 1), (b, 0)]
        for i in range(len(pr)-1): 
            (a, q0), (b, q1) = pr[i], pr[i+1]
            if b-a < 1e-4: continue
            nn = norm(V(b-a, (q1-q0)*.035, 0)); xx = lambda q: L-.022-.035*q; t.tri(A, [(xx(q0), a, z0+.05), (xx(q1), b, z0+.05), (xx(q1), b, z1-.05), (xx(q0), a, z1-.05)], [nn]*4, [(0, 1, 2), (0, 2, 3)] if s*0+1 > 0 and np.cross(V(0, b-a, 0), V(0, 0, 1))[0] > 0 else [(0, 2, 1), (0, 3, 2)], .5 if q0 != q1 else 0)
        for z in (s*.27, s*.86):
            t.rod('P_steel', (L+.030, .06, z), (L+.030, H-.07, z), .0175, 9); [t.box('P_steel', L-.012, L+.052, y-.03, y+.03, z-.045, z+.045, ed=.006) for y in (.58, 1.28, 2.02)]; [(t.box('P_steel', L-.01, L+.055, y-.045, y+.045, z-.05, z+.05, ed=.008)) for y in (.075, H-.075)]; t.box('P_steel', L+.045, L+.060, 1.02, 1.05, *sorted((z, z+s*-.36 if abs(z) > .5 else z+s*.36)), ed=.003); t.box('P_steel', L-.005, L+.062, .99, 1.09, *sorted((z+(-s*.33 if abs(z) > .5 else s*.33)-.03, z+(-s*.33 if abs(z) > .5 else s*.33)+.03)), ed=.005)
        for y in (.42, 1.0, 1.62, 2.2): t.rod('P_steel', (L-.004, y-.05, s*(B-.15)), (L-.004, y+.05, s*(B-.15)), .018, 8); t.box('P_steel', L-.02, L-.006, y-.04, y+.04, *sorted((s*(B-.15), s*(B-.30))), ed=.003)
    return t
@asset
def boxa(): boxc_(3).save(f'{OUT}/boxa.hard', lods=(1,), dist=(24, 90), ao=.9, more=(boxc_(3, True),))
@asset
def boxb(): boxc_(8).save(f'{OUT}/boxb.hard', lods=(1,), dist=(24, 90), ao=.9, more=(boxc_(8, True),))
@asset
def mast():
    """eight lamps on a ring, seventeen metres up"""
    def go(lo):
        t = Thing(); n = 6 if lo else 12; G = 'P_galv'; u = dict(ed=0) if lo else {}
        t.box('P_conc', -.55, .55, -.3, .42, -.55, .55, ed=0 if lo else .04); t.lathe(G, [(.25, .46), (.235, 1.2), (.125, 16.9), (.10, 17.0), (0, 17.02)], n, hard=20)
        if not lo:
            t.lathe(G, [(0, .42), (.42, .42), (.42, .46), (.25, .46)], 20); [t.bolt('P_steel', (math.cos(a)*.35, .46, math.sin(a)*.35), (0, 1, 0), r=.032, h=.05) for a in np.arange(0, TAU, TAU/8)]; [t.slab(G, [(0, 0), (.15, 0), (0, .24)], .012, m=R('y', a)@T(.24, .46, -.006)) for a in np.arange(TAU/16, TAU, TAU/8)]; t.box(G, -.10, .10, .78, 1.48, .195, .245, ed=.01); t.box('P_haz', -.552, .552, .12, .38, -.552, .552, ed=.04, skip='yY'); [t.lathe(G, [(r+.012, y-.05), (r+.012, y+.05)], n) for y, r in ((6.2, .197), (11.6, .160))]
        t.ring(G, (0, 16.75, 0), (0, 1, 0), .80, .035, 8 if lo else 24, 4 if lo else 8); [t.rod(G, (math.cos(a)*.1, 16.95, math.sin(a)*.1), (math.cos(a)*.80, 16.75, math.sin(a)*.80), .022, 4 if lo else 6, cap=False) for a in np.arange(0, TAU, TAU/4)]
        for a in np.arange(TAU/16, TAU, TAU/8):
            d = V(math.cos(a)*.62, -1, math.sin(a)*.62); p = V(math.cos(a)*.92, 16.52, math.sin(a)*.92)
            if lo: 
                with t.at(frame(p, d)): t.box('P_dark', -.25, .25, -.19, .19, -.12, .05, ed=0); t.box('P_head', -.215, .215, -.155, .155, .05, .062, ed=0, skip='xXyYz')
            else: t.flood(p, d, 1.1, lamp='P_head')
        t.rod(G, (0, 17, 0), (0, 18.1, 0), .014, 5, cap=False); return t
    go(0).save(f'{OUT}/mast.hard', lods=(1,), dist=(45,), ao=1.4, more=(go(1),))
@asset
def edge():
    """six and a half metres of the edge of the quay: a kerb of concrete blocks with a steel hoop in each, and a fender over the side"""
    t = Thing()
    for x in (-2.17, 0, 2.17): t.box('P_conc', x-.95, x+.95, 0, .30, -.17, .17, ed=.03); t.box('P_haz', x-.95, x+.95, .055, .255, .172, .176, ed=0); t.pipe('P_yel', [(x-.55, .28, 0), (x-.55, .62, 0), (x-.50, .69, 0), (x+.50, .69, 0), (x+.55, .62, 0), (x+.55, .28, 0)], .028, 8)
    t.box('P_steel', -3.25, 3.25, -.25, .012, -.47, -.43, ed=.008, sub=9); t.lathe('P_rub', [(.20, 0), (.44, 0), (.47, .03), (.47, 1.45), (.44, 1.48), (.20, 1.48)], 22, T(-.74, -1.15, -.78)@R('z', -PI/2), wear=0); [t.pipe('P_rail', [(x, -.05, -.48), (x*.7, -.55, -.62), (x*.45, -1.10, -.80)], .022, 5) for x in (-1.5, 1.5)]
    t.save(f'{OUT}/edge.hard', lods=(1, .30), dist=(26,), ao=1.0, floor=False)
@asset
def bollard():
    t = Thing(); t.lathe('P_yelb', [(.42, 0), (.42, .05), (.36, .08), (.24, .16), (.20, .28), (.21, .40), (.30, .48), (.37, .54), (.38, .62), (.33, .68), (.16, .72), (0, .73)], 24, hard=60); [t.bolt('P_steel', (math.cos(a)*.37, .05, math.sin(a)*.37), (0, 1, 0), r=.035, h=.045) for a in np.arange(0, TAU, TAU/6)]; t.box('P_conc', -.6, .6, -.1, .02, -.55, .55, ed=.015)
    for k in range(3): t.pipe('P_rope', [(math.cos(a)*.285, .26+k*.055+.01*math.sin(a*2+k), math.sin(a)*.285) for a in np.linspace(0, TAU, 18)[:-1]], .032, 6, close=True)
    t.save(f'{OUT}/bollard.hard', lods=(1, .25), dist=(24,), ao=.7)
def glasscab(t, x0, x1, y0, y1, z0, z1, A='P_a', r=.05, door=None):
    """a cab: posts, roof, glass"""
    [t.box(A, x-r, x+r, y0, y1, z-r, z+r, ed=.012) for x in (x0+r, x1-r) for z in (z0+r, z1-r)]; t.box(A, x0-.06, x1+.06, y1-.03, y1+.10, z0-.10, z1+.05, ed=.04); [t.box(A, x0, x1, y, y+.07, z-r*.8, z+r*.8, ed=.01) for y in (y0,) for z in (z0+r, z1-r)]; [t.box(A, x-r*.8, x+r*.8, y0, y0+.07, z0, z1, ed=.01) for x in (x0+r, x1-r)]
    [t.box('P_glass', *q, y0+.06, y1-.03, *w, ed=0) for q, w in (((x0+2*r, x1-2*r), (z0+r-.006, z0+r)), ((x0+2*r, x1-2*r), (z1-r, z1-r+.006)), ((x0+r-.006, x0+r), (z0+2*r, z1-2*r)), ((x1-r, x1-r+.006), (z0+2*r, z1-2*r)))]
def seat(t, x, y, z, yaw=0):
    with t.at(T(x, y, z), R('y', yaw)): t.box('P_dark', -.26, .26, 0, .13, -.28, .24, ed=.05); t.box('P_dark', -.25, .25, .10, .78, .20, .33, ed=.05); t.box('P_dark', -.15, .15, .80, 1.0, .24, .33, ed=.04); t.box('P_dark', -.18, .18, -.28, 0, -.16, .16, ed=.02)
def stacker(t, a=20., ext=2.2):
    """what lifts a whole container and carries it about: nose to -z"""
    A, D = 'P_a', 'P_dark'; RR, w = .86, .48
    for s in (-1, 1): [t.tyre('P_rub', 'P_rim', RR, w, .40, T(s*(1.35+o), RR, -2.6)@R('y', s*PI/2), lug=22, n=30) for o in (0, .54)]; t.tyre('P_rub', 'P_rim', RR, w, .40, T(s*1.30, RR, 3.35)@R('y', s*PI/2), lug=22, n=30)
    t.box(D, -2.05, 2.05, .62, 1.10, -2.95, -2.25, ed=.04); t.box(D, -1.1, 1.1, .6, 1.05, 3.05, 3.65, ed=.04); [t.slab(A, [(-3.3, .95), (-3.0, .70), (3.9, .70), (4.25, 1.0), (4.25, 1.75), (2.4, 1.85), (-1.3, 1.55), (-3.3, 1.55)], .07, ed=.012, m=T(s*.80-.035*s-.035, 0, 0)@R('y', -PI/2)) for s in (-1, 1)]; t.box(D, -.78, .78, .72, .80, -3.0, 4.1, ed=0, sub=9); t.box(A, -.78, .78, 1.45, 1.52, -3.2, .2, ed=.01)
    t.slab(A, [(-1.52, .62), (1.52, .62), (1.62, .9), (1.62, 1.92), (1.40, 2.18), (-1.40, 2.18), (-1.62, 1.92), (-1.62, .9)], 1.15, ed=.05, m=T(0, 0, 3.95)); t.box(A, -1.50, 1.50, 1.12, 2.02, 1.75, 3.95, ed=.06); [t.box(D, *sorted((s*1.50, s*1.512)), 1.3, 1.9, 2.0, 3.3, ed=0) for s in (-1, 1)]; [t.box(D, *sorted((s*1.505, s*1.53)), 1.32+i*.07, 1.345+i*.07, 2.02, 3.28, ed=0) for s in (-1, 1) for i in range(9)]; t.box(D, -1.0, 1.0, 1.05, 1.9, 5.095, 5.11, ed=0); [t.box(D, -1.0, 1.0, 1.08+i*.10, 1.12+i*.10, 5.10, 5.14, ed=.004) for i in range(8)]
    for s in (-1, 1): t.box(A, *sorted((s*.84, s*2.40)), 1.78, 1.84, -3.55, -1.65, ed=.02); t.box(A, *sorted((s*2.34, s*2.40)), 1.45, 1.82, -3.55, -1.65, ed=.02); t.box(A, *sorted((s*.84, s*1.68)), 1.80, 1.86, 2.45, 4.2, ed=.02); t.box('P_steel', *sorted((s*1.0, s*1.75)), .95, 1.40, -1.5, .9, ed=.05); [t.box(D, *sorted((s*1.75, s*1.95)), y, y+.03, -.5, .05, ed=.005) for y in (.55, .95, 1.38)]; t.rail('P_yelp', [(s*1.65, 1.86, 1.6), (s*1.65, 1.86, 3.9)], h=.95, step=1.2, n=6, toe=False); t.box('P_redl', s*1.35-.12, s*1.35+.12, 1.62, 1.74, 5.10, 5.118, ed=0); t.flood((s*1.25, 1.35, -3.38), (0, -.2, -1), .62, yoke=False); t.box('P_haz', *sorted((s*1.0, s*1.58)), .70, .96, 5.10, 5.108, ed=0)
    t.box(A, -.62, .62, 1.5, 1.62, -2.1, .2, ed=.02); glasscab(t, -.72, .72, 1.62, 3.32, -1.85, -.05, A='P_dark'); seat(t, 0, 2.05, -.75, 0); t.box(D, -.5, .5, 2.15, 2.45, -1.62, -1.42, ed=.05); t.ring(D, (0, 2.62, -1.32), (0, .5, -1), .19, .018, 18, 6); t.rod(D, (.5, 3.42, -.3), (.5, 3.54, -.3), .07, 10); t.rod('P_amber', (.5, 3.54, -.3), (.5, 3.72, -.3), .065, 12); [t.flood((s*.55, 3.50, -1.9), (0, -.45, -1), .5, yoke=False) for s in (-1, 1)]
    [t.slab(A, [(2.55, 1.9), (4.45, 1.9), (4.45, 2.6), (4.15, 4.02), (3.65, 4.05), (3.25, 3.6)], .07, ed=.012, m=T(s*.60-.035, 0, 0)@R('y', -PI/2)) for s in (-1, 1)]; pv = V(0, 3.72, 3.92); t.rod('P_steel', pv-V(.75, 0, 0), pv+V(.75, 0, 0), .11, 14)
    with t.at(T(*pv), R('x', math.radians(a))):
        L = 7.6; t.box(D, -.40, .40, -.46, .42, -L, .35, ed=.05, sub=2); [t.box(D, -.45, .45, -.51, .47, -q-.09, -q+.09, ed=.02) for q in (L-.1, L*.5)]; t.box(D, -.31, .31, -.36, .32, -L-ext, -L, ed=.03); t.box(D, -.36, .36, -.56, .40, -L-ext-.5, -L-ext, ed=.05); [t.pipe('P_cable', [(x, .46, -1), (x, .47, -L*.55), (x, .46, -L+.2), (x, .55, -L-ext*.6), (x, .30, -L-ext-.3)], .022, 6) for x in (-.16, -.09, .09, .16)]; t.box('P_wht', -.404, -.400, -.10, .12, -L*.74, -L*.30, ed=0); t.box('P_wht', .400, .404, -.10, .12, -L*.74, -L*.30, ed=0)
        tip = (t.f[-1]@V(0, -.35, -L-ext-.25, 1))[:3]; lug = [(t.f[-1]@V(s*.52, -.30, -3.9, 1))[:3] for s in (-1, 1)]; t.box(D, -.60, .60, -.50, -.10, -4.1, -3.7, ed=.03)
    for s, q in zip((-1, 1), lug): p = V(s*.95, 1.25, -1.9); d = q-p; l = np.linalg.norm(d); d /= l; t.rod(D, p, p+d*min(l*.66, 2.7), .135, 16); t.rod('P_chrome', p+d*min(l*.6, 2.6), q, .085, 14); t.rod('P_steel', p-V(.16, 0, 0), p+V(.16, 0, 0), .10, 10)
    t.box(D, tip[0]-.28, tip[0]+.28, tip[1]-.75, tip[1]+.10, tip[2]-.28, tip[2]+.28, ed=.05); t.lathe(D, [(0, 0), (.55, 0), (.55, .22), (.42, .30), (0, .30)], 22, T(tip[0], tip[1]-1.02, tip[2])); spreader(t, T(tip[0], tip[1]-1.50, tip[2])@S(1, 1, 1)); return tip-V(0, 1.52, 0)
@asset
def reach():
    t = Thing(); k = stacker(t, 27., 1.7); print('   its spreader hangs at', np.round(k, 2)); t.save(f'{OUT}/reach.hard', lods=(1, .28, .07), dist=(28, 75), ao=1.6, err=.03)
@asset
def reachl():
    t = Thing(); k = stacker(t, 9., .25); print('   its spreader hangs at', np.round(k, 2)); t.save(f'{OUT}/reachl.hard', lods=(1, .28, .07), dist=(28, 75), ao=1.6, err=.03)
def wheelset(t, z, dual, Rw=.51, w=.27, x=1.02): [t.tyre('P_rub', 'P_rim', Rw, w, .285, T(s*(x+o), Rw, z)@R('y', s*PI/2), lug=0, n=30, depth=.008, deep=.30) for s in (-1, 1) for o in ((0, -.33) if dual else (0,))]
@asset
def tug():
    """the short ugly tractor of every American port, nose to -z"""
    t = Thing(); A, D = 'P_a', 'P_dark'; wheelset(t, -1.45, 0); wheelset(t, 1.45, 1)
    for s in (-1, 1): t.chan(D, (s*.43, .82, -2.1), (s*.43, .82, 2.25), .26, .07*1, .01); t.box(A, *sorted((s*.72, s*1.22)), 1.02, 1.06, -2.0, -.88, ed=.01); t.box(A, *sorted((s*1.17, s*1.22)), .80, 1.05, -2.0, -.88, ed=.01); [t.box(D, *sorted((s*.80, s*1.22)), y, y+.03, -.62, -.20, ed=.006) for y in (.42, .74)]; t.box(D, *sorted((s*.52, s*1.12)), .45, .98, -.10, .62, ed=.06); t.box(D, *sorted((s*.60, s*1.20)), .08, .62, 2.16, 2.18, ed=.004); t.flood((s*.92, .84, -2.36), (0, -.12, -1), .55, yoke=False, body=D); t.box('P_amber', s*1.12-.05, s*1.12+.05, .78, .90, -2.33, -2.30, ed=0); t.box('P_redl', s*.95-.10, s*.95+.10, .88, .98, 2.26, 2.28, ed=0)
    t.box(D, -1.20, 1.20, .48, .74, -2.38, -2.18, ed=.04); t.box('P_haz', -1.1, 1.1, .52, .70, -2.386, -2.382, ed=0); t.box(D, -.42, .42, .6, 1.25, -2.05, -.6, ed=.06); t.box(A, -1.18, .10, 1.02, 1.75, -2.18, -.55, ed=.06, sub=1); t.box(A, .16, 1.16, 1.02, 1.62, -2.12, -.62, ed=.08); [t.box(D, .22, 1.10, 1.08+i*.075, 1.11+i*.075, -2.135, -2.115, ed=0) for i in range(7)]
    glasscab(t, -1.18, .10, 1.72, 2.86, -2.16, -.56, A=A, r=.045); seat(t, -.55, 1.45, -1.15); t.ring(D, (-.55, 2.02, -1.72), (0, .6, -1), .22, .018, 18, 6); t.rod(D, (-.55, 1.5, -2.0), (-.55, 2.0, -1.74), .03, 8); t.box(D, -1.1, .02, 1.72, 1.92, -2.12, -1.85, ed=.04); t.rod(D, (-.54, 2.96, -1.0), (-.54, 3.05, -1.0), .07, 10); t.rod('P_amber', (-.54, 3.05, -1.0), (-.54, 3.22, -1.0), .065, 12)
    t.pipe('P_steel', [(.62, 1.5, -.66), (.62, 2.0, -.55), (.62, 2.95, -.55), (.66, 3.10, -.48)], .065, 12); t.lathe('P_steel', [(.10, 1.72), (.10, 2.55)], 14, T(.62, 0, -.55)); [t.pipe(D, [(s*1.20-.02, 1.95, -2.05), (s*1.48-.02, 2.05, -2.15), (s*1.48-.02, 2.5, -2.15)], .016, 6) for s in (-1,)]; t.box(D, -1.60, -1.40, 2.02, 2.50, -2.19, -2.14, ed=.02)
    t.slab(D, [(-.48, 0), (.48, 0), (.48, .5), (.16, .95), (.10, .55), (-.10, .55), (-.16, .95), (-.48, .5)], .09, ed=.02, m=T(0, 1.16, .95)@R('x', PI/2+.10)); t.box(D, -.38, .38, .95, 1.10, .9, 1.7, ed=.03); [t.rod('P_chrome', (s*.30, .85, .5), (s*.30, 1.12, 1.05), .05, 10) for s in (-1, 1)]; [t.pipe(c, [(x, 1.5, -.52), (x, 1.25, -.1), (x+.02, 1.2, .5), (x, 1.35, 1.0)], .014, 5) for x, c in ((-.2, 'P_cable'), (-.13, 'P_red'), (-.06, 'P_cable'))]; t.box('P_wht', -1.186, -1.182, 1.22, 1.52, -1.7, -1.1, ed=0)
    t.save(f'{OUT}/tug.hard', lods=(1, .28, .07), dist=(24, 65), ao=1.0, err=.03)
@asset
def cart():
    """the trailer that goes behind it: a frame with guides at the corners. Its front at -z"""
    t = Thing(); D = 'P_a'; L = 6.2
    for s in (-1, 1): t.ibeam(D, (s*.48, 1.02, -L), (s*.48, 1.02, L), .36, .16, .018, .010); t.ibeam(D, (s*1.18, 1.12, -L), (s*1.18, 1.12, L), .18, .09, .010, .008)
    for z in np.linspace(-L, L, 12): t.box(D, -1.20, 1.20, 1.02, 1.20, z-.05, z+.05, ed=.006)
    for z in (-L, L):
        for s in (-1, 1): o = math.copysign(1, z); t.slab('P_yel', [(0, 0), (.16, 0), (.30, .34), (.26, .36), (.06, .10), (0, .10)], .30, m=T(s*1.20, 1.20, z-.15-o*.25)@S(s, 1, 1)); t.slab('P_yel', [(0, 0), (.14, 0), (.28, .34), (.24, .36), (.06, .10), (0, .10)], .34, m=T(s*.95-.17*1, 1.20, z)@R('y', -o*PI/2)@T(0, 0, -.34 if o > 0 else 0))
    for z in (3.7, 4.95): t.rod('P_dark', (-1.0, .51, z), (1.0, .51, z), .07, 10); wheelset(t, z, 1); [t.box('P_dark', s*.48-.05, s*.48+.05, .55, .86, z-.5, z+.5, ed=.02) for s in (-1, 1)]
    for s in (-1, 1): t.beam('P_dark', (s*.70, 0.05, -2.9), (s*.70, 1.0, -2.9), .13, ed=.01); t.box('P_dark', s*.70-.16, s*.70+.16, .02, .06, -3.1, -2.7, ed=.01); t.beam('P_dark', (s*.70, .35, -2.9), (s*.48, .95, -2.1), .06, ed=0); t.box('P_redl', s*.95-.14, s*.95+.14, .98, 1.08, L+.05, L+.062, ed=0); t.box('P_dark', *sorted((s*.55, s*1.18)), .22, .80, L-.35, L-.33, ed=0)
    t.box('P_haz', -1.2, 1.2, 1.04, 1.18, L+.045, L+.05, ed=0); t.save(f'{OUT}/cart.hard', lods=(1, .30, .08), dist=(24, 65), ao=1.0, err=.03)
@asset
def fork():
    """a forklift, its forks at -z"""
    t = Thing(); A, D = 'P_a', 'P_dark'; [t.tyre('P_rub', 'P_rim', .36, .24, .20, T(s*.52, .36, -.62)@R('y', s*PI/2), lug=18, n=24, depth=.015) for s in (-1, 1)]; [t.tyre('P_rub', 'P_rim', .28, .18, .15, T(s*.48, .28, .92)@R('y', s*PI/2), lug=16, n=22, depth=.012) for s in (-1, 1)]
    t.box(A, -.56, .56, .30, .52, -.90, 1.2, ed=.04); t.box(A, -.55, .55, .52, 1.02, .10, 1.10, ed=.07); t.slab(A, [(-.58, .24), (.58, .24), (.60, .5), (.60, .98), (.50, 1.12), (-.50, 1.12), (-.60, .98), (-.60, .5)], .48, ed=.07, m=T(0, 0, 1.06)); t.lathe('P_wht', [(0, -.45), (.10, -.44), (.17, -.38), (.17, .38), (.10, .44), (0, .45)], 18, T(0, 1.30, 1.18)@R('z', PI/2)); seat(t, 0, 1.00, .36); t.ring(D, (0, 1.36, -.30), (0, 1, .7), .17, .016, 16, 6); t.rod(D, (0, .85, -.62), (0, 1.35, -.32), .03, 8); t.box(D, -.50, .50, .52, .95, -.72, -.55, ed=.03)
    for s in (-1, 1): t.pipe(D, [(s*.50, .9, -.60), (s*.48, 1.5, -.52), (s*.46, 2.12, -.30), (s*.46, 2.16, .85), (s*.50, 1.05, 1.15)], .035, 8); t.flood((s*.44, 2.05, -.38), (0, -.35, -1), .36, yoke=False); t.chan(D, (s*.34-(.07 if s > 0 else 0), .10, -.86), (s*.34-(.07 if s > 0 else 0), 2.45, -.90), .12, .07, .012, up=(0, 0, 1)); t.chan(D, (s*.25-(.05 if s > 0 else 0), .18, -.88), (s*.25-(.05 if s > 0 else 0), 2.55, -.92), .10, .05, .012, up=(0, 0, 1)); t.rod('P_chrome', (s*.24, .3, -.80), (s*.24, 2.4, -.83), .028, 8); t.box(D, s*.27-.055, s*.27+.055, .30, .345, -2.10, -.99, ed=.006); t.box(D, s*.27-.055, s*.27+.055, .30, .92, -1.03, -.98, ed=.006)
    [t.beam(D, (-.46, 2.16, z), (.46, 2.16, z), .03, ed=0) for z in np.linspace(-.25, .8, 8)]; t.box(D, -.52, .52, .82, .92, -.985, -.94, ed=.008); t.box(D, -.52, .52, .36, .45, -.985, -.94, ed=.008); [t.beam(D, (x, .9, -.96), (x, 1.5, -.96), .03, ed=0) for x in np.linspace(-.5, .5, 7)]; t.beam(D, (-.52, 1.5, -.96), (.52, 1.5, -.96), .04, ed=0); t.box(D, -.38, .38, 2.40, 2.48, -.96, -.84, ed=.01); t.rod('P_amber', (0, 2.2, .78), (0, 2.34, .78), .055, 12); t.save(f'{OUT}/fork.hard', lods=(1, .30, .09), dist=(18, 50), ao=.8, err=.03)
@asset
def tower():
    """a lamp on wheels: its own engine, four floods on a mast"""
    t = Thing(); A, D = 'P_yel', 'P_dark'; t.box(A, -.66, .66, .52, 1.42, -.95, .95, ed=.05); t.box(D, -.70, .70, .42, .54, -1.15, 1.15, ed=.02); [t.box(D, *sorted((s*.655, s*.672)), .68+i*.07, .71+i*.07, -.75, -.1, ed=0) for s in (-1, 1) for i in range(9)]; [t.box('P_dark', *sorted((s*.66, s*.668)), .66, 1.34, .05, .80, ed=.004) for s in (-1, 1)]; [t.tyre('P_rub', 'P_rim', .33, .20, .20, T(s*.86, .33, 0)@R('y', s*PI/2), lug=0, n=24, depth=.006) for s in (-1, 1)]; [t.box(A, *sorted((s*.74, s*.98)), .68, .71, -.42, .42, ed=.01) for s in (-1, 1)]; t.beam(D, (0, .46, -1.1), (0, .46, -2.0), .08, ed=.01); t.rod(D, (0, .05, -1.8), (0, .75, -1.8), .035, 8); t.pipe('P_steel', [(.45, 1.42, .6), (.45, 1.62, .6), (.45, 1.68, .72)], .035, 8)
    for s in (-1, 1):
        for z in (-.95, .95): t.box(D, *sorted((s*.66, s*1.25)), .44, .51, z-.035, z+.035, ed=.004); t.rod(D, (s*1.22, .04, z), (s*1.22, .62, z), .025, 7); t.lathe(D, [(.11, 0), (.11, .03), (.03, .05)], 12, T(s*1.22, .0, z))
    t.beam('P_galv', (0, 1.42, 1.02), (0, 4.2, 1.02), .11, ed=.008); t.beam('P_galv', (0, 2.9, 1.02), (0, 6.35, 1.02), .08, ed=.006); t.box(D, -.10, .10, .5, 1.5, .93, 1.12, ed=.01); t.beam('P_galv', (-.95, 6.35, 1.02), (.95, 6.35, 1.02), .06, ed=.006); [t.flood((x, 6.58, .98), (x*.18, -.62, -1), .95, lamp='P_cold') for x in (-.80, -.28, .28, .80)]; t.pipe('P_cable', [(.07, 1.5, 1.08), (.08, 3, 1.1), (.09, 4.5, 1.08), (.08, 6.3, 1.05)], .012, 5); t.save(f'{OUT}/tower.hard', lods=(1, .28), dist=(26,), ao=.8)
@asset
def worklamp():
    """two floods on a bar that is clamped to the upper edge of a stack, its cable hanging down; they look out along +z and down"""
    t = Thing(); t.beam('P_steel', (-.55, .42, .12), (.55, .42, .12), .05, ed=.004); [t.beam('P_steel', (x, .0, -.10), (x, .44, .12), .045, ed=.004) for x in (-.42, .42)]; [t.box('P_steel', x-.06, x+.06, -.16, .03, -.14, .03, ed=.008) for x in (-.42, .42)]; [t.flood((x, .30, .30), (x*.5, -1, .62), .92, body='P_yel', lamp='P_head', yoke=False) for x in (-.34, .34)]
    t.pipe('P_cable', [(-.34, .36, .10), (-.10, .28, .06), (.30, .33, .04), (.46, -.1, .04), (.47, -1.2, .03), (.50, -2.4, .04)], .012, 5); t.box('P_yel', .40, .60, -.62, -.36, .005, .09, ed=.02); t.save(f'{OUT}/worklamp.hard', lods=(1,), dist=(40,), ao=.5, floor=False)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
