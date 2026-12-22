"""Cape Cod dune plants, built leaf by leaf and photographed flat into one atlas the game cuts its shrubs and trees from.
usage: plants.py <out dir for textures> [cell numbers]      4 x 4 cells of 512 px:
 0,1 bayberry   2,3 beach rose (hips; flower)   4,5 beach plum (leaves; fruit)   6 beach rose, leaves only   7 seaside goldenrod
 8,9,10 pitch pine   11,14 red cedar   12 hydrangea leaves   13 hydrangea bloom   15 bare twigs
writes plants_b.webp (colour with occlusion, alpha) and plants_n.jpg (normal.x, normal.y, how much light passes through)"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import cv2
lin = lambda h: hexc(h)**2.2
class Bag:
    """triangles with colour and translucency, gathered into one mesh"""
    def __init__(s): s.V, s.F, s.C, s.T, s.n = [], [], [], [], 0
    def add(s, V, F, C, t): V = np.asarray(V, float); s.V.append(V); s.F += [tuple(int(i)+s.n for i in f) for f in F]; s.C.append(np.broadcast_to(np.asarray(C, float), (len(V), 3))); s.T.append(np.full(len(V), float(t))); s.n += len(V)
norm = lambda v: v/max(np.linalg.norm(v), 1e-9)
def rotv(v, a, t): a = norm(a); return v*math.cos(t) + np.cross(a, v)*math.sin(t) + a*a.dot(v)*(1-math.cos(t))
def frame(d, up): d = norm(d); u = up - d*d.dot(up); u = norm(u) if np.linalg.norm(u) > 1e-6 else norm(np.cross(d, [1, 0, 0])); return d, np.cross(d, u), u      # along, side, face
def leaf(b, p, d, up, L, W, prof, col, r, fold=.35, droop=.5, teeth=0, rug=0, tip=None, vein=1.18, t=1., nu=4, nv=12):
    """a blade: prof(t) half width; fold = V across the midrib; droop = bend along it; teeth = saw edge; rug = puckering between veins"""
    d, s, u = frame(np.array(d, float), np.array(up, float)); V, C = [], []; tw = r.normal(0, .18); wav = r.uniform(0, 6); c0 = np.array(col); ph = r.uniform(0, 6.28); q = np.array(p, float); dd = d.copy(); uu = u.copy()
    for j in range(nv+1):
        v = j/nv; w = prof(v)*W/2*(1 + (teeth*(1 if j % 2 else -1) if 0 < j < nv else 0)); a = tw*v; ss_ = s*math.cos(a) + uu*math.sin(a); un = np.cross(ss_, dd)*-1 if False else np.cross(dd, ss_)*-1
        un = norm(np.cross(ss_, dd))*np.sign(np.dot(np.cross(ss_, dd), uu) or 1)
        for i in range(-nu, nu+1):
            x = i/nu; h = abs(x)*math.tan(fold)*w + rug*L*math.sin(v*math.pi*nv*.62 + abs(x)*2.2)*(1-abs(x))*.6*(abs(x) > .05) + .015*L*math.sin(v*7+wav)*x; V.append(q + ss_*x*w + un*h); vn = 1 + (vein-1)*(abs(x) < .13) + (vein-1)*.55*(math.sin(v*math.pi*nv*.62+abs(x)*3.1+ph*0) > .72)*(abs(x) >= .13); e = 1 - .16*abs(x)**3; k = c0*vn*e*(1.06-.12*v)
            if tip is not None: m = np.clip((v*.75+abs(x)*.45-.78)*4 + r.normal(0, .15), 0, 1)*tip[1]; k = k*(1-m) + np.array(tip[0])*m
            C.append(k)
        if j < nv: st = L/nv; ang = -droop/nv; dd = norm(rotv(dd, s, ang if np.dot(rotv(dd, s, .1), uu) < np.dot(dd, uu) else -ang) if False else dd*math.cos(droop/nv) - uu*math.sin(droop/nv)); uu = norm(uu - dd*dd.dot(uu)); q = q + dd*st
    m = 2*nu+1; F = [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(nv) for i in range(m-1)]; b.add(V, F, np.array(C), t)
def stem(b, pts, r0, r1, col, n=6, t=0.):
    pts = [np.array(p, float) for p in pts]; V, F = [], []
    for i, p in enumerate(pts):
        d = norm(pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]); u = norm(np.cross(d, [.31, .2, .93])); w = np.cross(d, u); R = r0+(r1-r0)*i/max(1, len(pts)-1); V += [p + (u*math.cos(a)+w*math.sin(a))*R for a in np.arange(n)/n*2*math.pi]
    for i in range(len(pts)-1): F += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
    b.add(V, F, col, t)
def ball(b, c, rad, col, t=0., sq=1., axis=(0, 1, 0), n=12, m=8, spot=None):
    a, s, u = frame(np.array(axis, float), np.array([.2, .1, 1.])); V, C = [], []; col = np.array(col)
    for j in range(m+1):
        th = math.pi*j/m
        for i in range(n): ph = 2*math.pi*i/n; dr = a*math.cos(th)*sq + (s*math.cos(ph)+u*math.sin(ph))*math.sin(th); V.append(np.array(c)+dr*rad); C.append(col*(1 if spot is None or th > .5 else spot))
    b.add(V, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], np.array(C), t)
def path(p, d, L, r, n=6, wig=.12, up=0.):
    p = np.array(p, float); d = norm(np.array(d, float)); o = [p]; ds = []
    for _ in range(n): d = norm(d + r.normal(0, wig, 3)*np.array([1, 1, .6]) + np.array([0, up, 0])); p = p + d*L/n; o.append(p); ds.append(d)
    return o, ds
at = lambda P, t: (lambda k: P[k] + (P[k+1]-P[k])*(t*(len(P)-1)-k))(min(int(t*(len(P)-1)), len(P)-2))
pick = lambda r, *c: lin(c[r.integers(len(c))])*r.uniform(.82, 1.18)
Z = np.array([0, 0, 1.])
def shoot_leaves(b, P, ds, r, n, L, prof, W, cols, spread=1.05, t0=.12, roll=2.4, face=.55, **k):
    """leaves round a shoot in a spiral, tops turned a little to the light (the camera)"""
    for i in range(n):
        t = t0 + (1-t0)*i/max(1, n-1); p = at(P, min(t, .999)); d = ds[min(int(t*len(ds)), len(ds)-1)]; a = i*roll + r.normal(0, .25); s = norm(np.cross(d, [.2, .1, 1])); w = np.cross(d, s); o = s*math.cos(a)+w*math.sin(a); sp = spread*(1.12-.55*t) + r.normal(0, .12); q = d*math.cos(sp) + o*math.sin(sp); up = d*math.sin(sp) - o*math.cos(sp); up = norm(up*(1-face) + Z*face); l = L*r.uniform(.72, 1.12)*(.80+.5*math.sin(math.pi*min(1, t*.85+.1))); leaf(b, p, q, up, l, W*l/L*r.uniform(.9, 1.1), prof, cols(r), r, **k)
obl = lambda v: (math.sin(math.pi*min(1, v**1.45))**.8*.96 + .05)*(1 if v < .985 else .25)          # widest past the middle
ova = lambda v: (math.sin(math.pi*min(1, v**.80))**.85*.98 + .03)*(1 if v < .985 else .2)            # widest before the middle
def bayberry(b, r, sc):
    c = lambda r: pick(r, '#6a7b3c', '#5c7034', '#77853f', '#667636') if r.random() > .05 else pick(r, '#857640', '#786339'); g = lin('#84796a')
    P, ds = path((0, 0, 0), (0, 1, 0), sc*.60, r, 6, .10); stem(b, P, .0030, .0018, g); T = [(P, ds, 17)]
    for t, a in ((.22, .75), (.36, -.8), (.52, .62), (.66, -.55), (.30, -.25), (.46, .15)): p = at(P, t); Q, dq = path(p, (math.sin(a), math.cos(a), r.uniform(-.45, .55)), sc*r.uniform(.34, .46)*(1.15-t*.5), r, 5, .10, .05); stem(b, Q, .0020, .0013, g); T.append((Q, dq, 14)); [ball(b, at(Q, .06+.05*k) + r.normal(0, .0028, 3), .0021, lin('#a3a9a6')*r.uniform(.8, 1.1)) for k in range(7)] if r.random() > .4 else None
    for Q, dq, n in T: shoot_leaves(b, Q, dq, r, n, .058, obl, .021, c, .92, .30, face=.42, fold=.20, droop=.35, nv=9, nu=3)
def compound(b, p, d, up, r, cols, L=.105, n=4):
    """rose leaf: pairs of leaflets and one at the end, on a bent stalk"""
    d, s, u = frame(np.array(d, float), np.array(up, float)); q = np.array(p, float); pts = [q]; fr = []
    for i in range(8): d = norm(d - u*.09 + r.normal(0, .03, 3)); u = norm(u - d*d.dot(u)); q = q + d*L/8; pts.append(q); fr.append((d, np.cross(d, u), u))
    stem(b, pts, .0011, .0007, lin('#7d8140'), 5, .4); base = cols(r)
    for k in range(n):
        t = .30 + .60*k/(n-1); dd, s_, u_ = fr[min(int(t*8), 7)]; pp = at(pts, t); l = .036*r.uniform(.85, 1.1)*(1-.18*abs(k/(n-1)-.55))
        for sg in (-1, 1): leaf(b, pp, dd*.42 + s_*sg*.92 + u_*.10, norm(u_ - s_*sg*.18), l, l*.60, ova, base*r.uniform(.9, 1.12), r, fold=.24, droop=.35, teeth=.055, rug=.030, nv=14, nu=3, vein=1.28)
    leaf(b, pts[-1], fr[-1][0], fr[-1][2], .040*r.uniform(.9, 1.1), .025, ova, base*r.uniform(.95, 1.1), r, fold=.22, droop=.35, teeth=.055, rug=.030, nv=14, nu=3, vein=1.28)
def hip(b, p, d, r): c = lin('#c8401c')*r.uniform(.8, 1.15); rad = .0115*r.uniform(.85, 1.15); o = np.array(p)+norm(np.array(d, float))*rad; ball(b, o, rad, c, .25, .82, d); [leaf(b, o+norm(np.array(d, float))*rad*.7, norm(np.array(d, float)*.8 + np.array([math.cos(a), math.sin(a)*.4, math.sin(a)])*.75), Z, .017, .0032, lambda v: 1-v*.75, lin('#6d7a3c'), r, droop=-.5, nv=4, nu=1) for a in np.arange(5)*1.257]
def rose(b, r, sc, hips=0, flower=0):
    c = lambda r: pick(r, '#5f7044', '#54663b', '#697848', '#59693c') if r.random() > .06 else pick(r, '#96893f', '#87703c'); g = lin('#7b6a4c')
    P, ds = path((0, 0, 0), (0, 1, 0), sc*.66, r, 7, .09); stem(b, P, .0036, .0022, g); T = [(P, ds)]
    for t, a in ((.20, .85), (.34, -.80), (.52, .55), (.62, -.5)): Q, dq = path(at(P, t), (math.sin(a), math.cos(a), r.uniform(-.4, .5)), sc*r.uniform(.28, .40), r, 5, .09, .04); stem(b, Q, .0024, .0016, g); T.append((Q, dq))
    for k, (Q, dq) in enumerate(T):
        n = 7 if k == 0 else 5
        for i in range(n): t = .25+.75*i/(n-1); p = at(Q, min(t, .999)); d = dq[min(int(t*len(dq)), len(dq)-1)]; a = i*2.4+k; s = norm(np.cross(d, [.2, .1, 1])); w = np.cross(d, s); o = s*math.cos(a)+w*math.sin(a); compound(b, p, d*.55+o*.85, norm(d*.6 - o*.4 + Z*.7), r, c, .098*r.uniform(.8, 1.1), 3 if r.random() < .35 else 4)
        if hips and k < 4: [hip(b, Q[-1] + r.normal(0, .010, 3), norm(np.array([r.normal(0, .5), .5, .75])), r) for _ in range(1 + (k % 2))]
    if flower:
        o = T[0][0][-1] + np.array([.0, .012, .035]);
        for k in range(5): a = k*1.257+.3; d = np.array([math.cos(a), math.sin(a), .22]); leaf(b, o+d*.004, d, Z-d*.3, .040, .044, lambda v: (math.sin(math.pi*min(1, v**1.25*.80+.04))**.7) if v < .97 else .62, lin('#c2478f')*r.uniform(.9, 1.15), r, fold=.04, droop=-.35, rug=.012, vein=1.06, nv=9)
        for k in range(46): a, q = r.uniform(0, 6.28), r.uniform(.002, .0085); ball(b, o + np.array([math.cos(a)*q, math.sin(a)*q, .008+r.uniform(0, .003)]), .0011, lin('#e6bc3a')*r.uniform(.8, 1.15), 0, 1, n=6, m=4)
def plum(b, r, sc, fruit=0):
    c = lambda r: pick(r, '#6d7c42', '#637338', '#7b8447', '#5d6e39') if r.random() > .09 else pick(r, '#865a3e', '#8d7a42'); g = lin('#5b463b')
    P, ds = path((0, 0, 0), (0, 1, 0), sc*.70, r, 7, .13); stem(b, P, .0036, .0018, g); T = [(P, ds, 13)]
    for t, a in ((.14, .9), (.26, -.95), (.40, .75), (.52, -.7), (.66, .55), (.76, -.45)): Q, dq = path(at(P, t), (math.sin(a), math.cos(a), r.uniform(-.5, .5)), sc*r.uniform(.28, .42)*(1.2-.5*t), r, 5, .12, .03); stem(b, Q, .0021, .0012, g); T.append((Q, dq, 9))
    for Q, dq, n in T: shoot_leaves(b, Q, dq, r, n, .050, ova, .026, c, 1.05, .16, face=.5, fold=.26, droop=.55, teeth=.03, nv=12, nu=3, vein=1.2)
    if fruit:
        for _ in range(7): Q = T[r.integers(len(T))][0]; p = at(Q, r.uniform(.15, .7)); rad = .0092*r.uniform(.85, 1.15); o = p + np.array([r.normal(0, .012), -.014, .016]); stem(b, [p, (p+o)/2+np.array([0, .003, 0]), o], .0007, .0006, lin('#7d7440'), 4); ball(b, o+np.array([0, -rad*.6, 0]), rad, lin(('#4a3a5c', '#5a3350', '#3f4468')[r.integers(3)])*1.25, .05, 1, n=14, m=10)
def goldenrod(b, r, sc):
    for x0, H in ((-.13, .92), (.13, .84), (.00, .66), (.25, .56)):
        P, ds = path((x0*sc, 0, r.uniform(-.02, .02)), (r.normal(0, .07), 1, 0), sc*H, r, 10, .04); stem(b, P, .0048, .0020, lin('#8a7a48'))
        for i in range(26): t = .03+.56*i/25; p = at(P, t); a = i*2.4; o = np.array([math.cos(a), .62, math.sin(a)]); leaf(b, p, o, norm(np.array([-o[0]*.4, 1, .75])), .135*(1.12-t)*r.uniform(.8, 1.15), .027, lambda v: math.sin(math.pi*min(1, v**.7*.97+.02))**.8, pick(r, '#72824a', '#677a41', '#7f8046'), r, fold=.16, droop=.75, nv=8, nu=2)
        n = int(60*H); side = r.uniform(-.5, .5)
        for i in range(n):                                             # each side branch arches over and is packed with small heads
            t = .56+.44*(i/n)**.9; p = at(P, min(t, .999)); a = i*2.4 + r.normal(0, .3); l = sc*(.105*math.sin(math.pi*(.10+.86*((1-t)/.44)**.7))+.012)*r.uniform(.75, 1.2); Q, dq = path(p, (math.cos(a)*.8+side*.3, .95, math.sin(a)*.6), l, r, 5, .06, -.13); stem(b, Q, .0008, .0005, lin('#8f8a45'), 4)
            for k in range(int(7+l*260)): q = at(Q, r.uniform(.05, .999)) + r.normal(0, .0042, 3) + np.array([0, .004, 0]); ball(b, q, .0043*r.uniform(.7, 1.2), lin(('#d9ab30', '#c99826', '#e0bb48', '#b98a2a')[r.integers(4)])*r.uniform(.82, 1.1), .35, 1.2, n=5, m=3)
def tuft(b, p, d, r, n, L, cols):
    d = norm(np.array(d, float)); s = norm(np.cross(d, [.2, .1, 1])); w = np.cross(d, s)
    for i in range(n):
        t = i/n; a = i*2.4+r.uniform(-.3, .3); th = 1.22-.95*t + r.normal(0, .13); o = s*math.cos(a)+w*math.sin(a); q = np.array(p)+d*(t-.75)*L*.95; c = cols(r)
        for k in range(3): dd = norm(d*math.cos(th)+o*math.sin(th) + r.normal(0, .085, 3)); l = L*r.uniform(.75, 1.1); nn = norm(np.cross(dd, Z)+1e-6); hw = .00085; e1 = q+dd*l*.5+r.normal(0, .0015, 3); e2 = q+dd*l + np.array([0, -.004, 0]); b.add([q-nn*hw, q+nn*hw, e1+nn*hw, e1-nn*hw, e2+nn*hw*.4, e2-nn*hw*.4], [(0, 1, 2, 3), (3, 2, 4, 5)], c*r.uniform(.85, 1.15), .8)
def cone(b, p, d, r, L=.045):
    d = norm(np.array(d, float)); s = norm(np.cross(d, [.2, .1, 1])); w = np.cross(d, s)
    for i in range(64): t = i/64; a = i*2.4; R = L*.42*math.sin(math.pi*(.12+.80*t))**.8; o = s*math.cos(a)+w*math.sin(a); leaf(b, np.array(p)+d*t*L+o*R*.3, norm(o+d*(.25+.9*t)), norm(d-o*.2), L*.30, L*.24, lambda v: .75+.3*v if v < .9 else .7, lin(('#7d6248', '#8f755a', '#6b523c')[r.integers(3)]), r, fold=.1, droop=-.3, nv=3, nu=1, t=0)
def pine(b, r, sc, kind):
    c = lambda r: pick(r, '#7c8740', '#6f7d38', '#8b9147', '#667433') if r.random() > .07 else pick(r, '#a07c44', '#8a6638'); g = lin('#7a5f45'); L = .092
    if kind == 2:                                                       # shoots seen from their ends, for the tops of clumps
        for x, y, k in ((0, .50, 1.25), (-.24, .27, .95), (.25, .30, 1.), (-.23, .73, .95), (.24, .74, .9), (.02, .14, .8)): tuft(b, (x*sc*.95, y*sc, r.uniform(-.02, .02)), (r.normal(0, .25), .25, 1), r, int(58*k), L*k*.95, c)
        return
    P, ds = path((0, 0, 0), (0, 1, 0), sc*.66, r, 7, .10); stem(b, P, .0062, .0030, g, 7); T = [(P[-1], ds[-1], 1.1)]
    for t, a in (((.30, .80), (.44, -.85), (.62, .62), (.74, -.60), (.52, .05)) if kind == 0 else ((.24, -.9), (.40, .85), (.56, -.65), (.70, .66), (.84, -.35))): Q, dq = path(at(P, t), (math.sin(a), math.cos(a), r.uniform(-.35, .5)), sc*r.uniform(.24, .36), r, 5, .10, .07); stem(b, Q, .0042, .0026, g, 6); T.append((Q[-1], dq[-1], r.uniform(.85, 1.05)))
    if kind == 1: cone(b, at(P, .34)+np.array([.02, 0, .02]), (.8, -.2, .6), r); cone(b, at(P, .40)+np.array([-.022, 0, .02]), (-.8, .1, .5), r, .040)
    for p, d, k in T: tuft(b, p, d, r, int(60*k), L*k, c)
def cedar(b, r, sc, k):
    c = lambda r: pick(r, '#566b3c', '#4c6236', '#647442', '#5b6a38') if r.random() > .10 else pick(r, '#7d6d40', '#86723f'); g = lin('#7a5844')
    def scale(Q, w):                                                    # cords of tiny overlapping scales
        n = len(Q)-1; cc = c(r)
        for i in range(n):
            d = norm(Q[i+1]-Q[i]); s = norm(np.cross(d, Z)); l = np.linalg.norm(Q[i+1]-Q[i]); ww = w*(1-.45*i/n); k_ = cc*(.88+.24*(i % 2)); b.add([Q[i]-s*ww, Q[i]+d*l*.5+Z*ww*.7, Q[i]+s*ww, Q[i+1]+d*l*.25-s*ww*.35, Q[i+1]+d*l*.25+s*ww*.35, Q[i]+d*l*.4-s*ww*1.35, Q[i]+d*l*.4+s*ww*1.35], [(0, 1, 5), (5, 1, 3), (1, 2, 6), (1, 6, 4), (1, 4, 3), (0, 2, 1)], k_, .35)
    def twig(p, d, L, lev, w):
        Q, dq = path(p, d, L, r, max(4, int(L/.0045)) if lev < 2 else 7, .035 if lev < 2 else .06, .02)
        if lev >= 2: stem(b, Q, .0030*(lev-1), .0015, g, 5)
        else: scale(Q, w)
        if lev:
            m = (0, 7, 9, 9)[lev]
            for i in range(m): t = .10+.88*i/(m-1); a = (1 if i % 2 else -1)*r.uniform(.45, .85); dd = dq[min(int(t*len(dq)), len(dq)-1)]; q = norm(np.array([dd[0]*math.cos(a)+dd[1]*math.sin(a), -dd[0]*math.sin(a)+dd[1]*math.cos(a), dd[2]*.6+r.uniform(-.35, .35)])); twig(at(Q, min(t, .999)), q, L*r.uniform(.36, .52)*(1.1-.45*t), lev-1, w)
    twig((0, 0, 0), (0, 1, 0), sc*.80, 3, .00125);
    if k: [ball(b, (r.uniform(-.26, .26)*sc, r.uniform(.25, .8)*sc, .02), .0030, lin('#7f97b8')*r.uniform(.8, 1.1), 0, 1, n=8, m=6) for _ in range(26)]
def hydrangea(b, r, sc):
    c = lambda r: pick(r, '#648540', '#587a36', '#6f8f48', '#5d7c3a'); P, ds = path((0, 0, 0), (0, 1, 0), sc*.66, r, 6, .05); stem(b, P, .0045, .0035, lin('#8a8a4c'))
    for i in range(20): t = .06+.93*i/19; a = i*1.571 + (i//2)*.55 + r.normal(0, .2); p = at(P, min(t, .999)); o = np.array([math.cos(a), .55, math.sin(a)*.9]); leaf(b, p, o, norm(np.array([-o[0]*.25, .45, 1.])), .140*r.uniform(.8, 1.1)*(1.12-.35*t), .088*(1.12-.35*t), ova, c(r), r, fold=.16, droop=.75, teeth=.022, rug=.008, nv=16, nu=4, vein=1.25)
def bloom(b, r, sc):
    """a mophead from above: a dome of four-petalled florets"""
    n = 150; o = np.array([0, sc/2, 0])
    for i in range(n):
        th = math.acos(1-i/n*.98); a = i*2.39996; d = np.array([math.sin(th)*math.cos(a), math.sin(th)*math.sin(a), math.cos(th)]); p = o + d*sc*.42*r.uniform(.93, 1.03)*np.array([1, 1, .8]); hue = ('#8ea3d2', '#7f94c8', '#a2b3dc', '#9a9ed0', '#b0a8d2', '#92abd2')[r.integers(6)]; s = norm(np.cross(d, [.3, .2, .9])); w = np.cross(d, s); a0 = r.uniform(0, 1.57); c = lin(hue)*r.uniform(.85, 1.12)
        for k in range(4): e = s*math.cos(a0+k*1.571)+w*math.sin(a0+k*1.571); leaf(b, p, e+d*.16, d-e*.2, .0145, .0145, lambda v: math.sin(math.pi*min(1, v**.8*.84+.10))**.7, c*r.uniform(.94, 1.06), r, fold=.05, droop=.22, nv=5, nu=2, vein=1.05, t=.7)
        ball(b, p+d*.0012, .0014, lin('#c9d3b0'), .2, 1, n=6, m=4)
def twigs(b, r, sc):
    g = lambda: lin(('#8b8173', '#7a6f61', '#958c80', '#6b5d50')[r.integers(4)])
    def tw(p, d, L, w, lev):
        Q, dq = path(p, d, L, r, 7, .16); stem(b, Q, w, w*.45, g(), 5)
        if lev: [tw(at(Q, t), norm(dq[min(int(t*7), 6)] + np.array([s_*r.uniform(.5, 1.1), .1, r.uniform(-.5, .5)])), L*r.uniform(.35, .55), w*.6, lev-1) for t, s_ in zip(np.linspace(.18, .92, 7), np.tile([1, -1], 4))]
    for x in (-.12, .05, .18): tw((x*sc, 0, 0), (x*1.4, 1, 0), sc*r.uniform(.62, .80), .0034, 3)
CELL = {0: (.27, lambda b, r, s: bayberry(b, r, s), 3), 1: (.27, lambda b, r, s: bayberry(b, r, s), 11), 2: (.31, lambda b, r, s: rose(b, r, s, 1), 4), 3: (.31, lambda b, r, s: rose(b, r, s, 1, 1), 5), 4: (.30, lambda b, r, s: plum(b, r, s), 6), 5: (.30, lambda b, r, s: plum(b, r, s, 1), 17), 6: (.31, lambda b, r, s: rose(b, r, s), 8), 7: (.92, goldenrod, 9),
        8: (.36, lambda b, r, s: pine(b, r, s, 0), 10), 9: (.36, lambda b, r, s: pine(b, r, s, 1), 12), 10: (.36, lambda b, r, s: pine(b, r, s, 2), 13), 11: (.30, lambda b, r, s: cedar(b, r, s, 0), 14), 12: (.33, hydrangea, 15), 13: (.19, bloom, 16), 14: (.30, lambda b, r, s: cedar(b, r, s, 1), 18), 15: (.55, twigs, 19)}

def photograph(b, sc, S, tag):
    """straight down on the spray lying flat: colour, normal, occlusion, translucency, with clean edges"""
    reset(); V = np.concatenate(b.V); me = bpy.data.meshes.new('p'); me.from_pydata(V.tolist(), [], b.F); me.update(); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); C = np.concatenate(b.C); T = np.concatenate(b.T)
    for n, d in (('col', np.c_[C, np.ones(len(C))]), ('tr', np.c_[T, T, T, np.ones(len(T))])): a = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', d.astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.update()
    sn = bpy.context.scene; sn.render.engine = 'CYCLES'; sn.cycles.device = 'CPU'; sn.cycles.use_denoising = False; sn.cycles.max_bounces = 0; sn.render.film_transparent = True; sn.render.resolution_x = sn.render.resolution_y = S; sn.render.image_settings.file_format = 'PNG'; sn.render.image_settings.color_mode = 'RGBA'; sn.render.image_settings.color_depth = '16'; sn.view_settings.view_transform = 'Raw'; sn.render.dither_intensity = 0; sn.render.threads_mode = 'AUTO'; sn.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sn.cycles.filter_width = 1.2
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = sc; cd.clip_end = 10; co = bpy.data.objects.new('c', cd); sn.collection.objects.link(co); co.location = (0, sc/2, 2); sn.camera = co; out = {}
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], ou.inputs[0]); me.materials.append(m); at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'col'; tr = nt.nodes.new('ShaderNodeAttribute'); tr.attribute_name = 'tr'; ge = nt.nodes.new('ShaderNodeNewGeometry'); ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = (.5, .5, .5); ma.inputs[2].default_value = (.5, .5, .5); nt.links.new(ge.outputs['Normal'], ma.inputs[0]); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = sc*.10
    for k, sk, spp in (('c', at_.outputs['Color'], 40), ('n', ma.outputs[0], 32), ('o', ao.outputs['AO'], 24), ('t', tr.outputs['Color'], 12)):
        nt.links.new(sk, em.inputs[0]); sn.cycles.samples = spp; f = f'/tmp/_pl_{tag}_{k}.png'; sn.render.filepath = f; bpy.ops.render.render(write_still=True); out[k] = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32)/65535
    return out
if __name__ == '__main__':
    OT = sys.argv[1]; ids = [int(a) for a in sys.argv[2:]] or list(range(16)); S = 512; cache = '/tmp/plants_cells'; os.makedirs(cache, exist_ok=True)
    for i in ids: sc, fn, seed = CELL[i]; b = Bag(); fn(b, np.random.default_rng(seed), sc); o = photograph(b, sc, S, i); np.savez(f'{cache}/{i}.npz', **o); print('cell', i, 'faces', len(b.F), 'cover %.2f' % o['c'][..., 3].mean(), flush=True)
    A = np.zeros((S*4, S*4, 4), np.float32); N = np.zeros((S*4, S*4, 3), np.float32)
    for i in range(16):
        if not os.path.exists(f'{cache}/{i}.npz'): continue
        o = np.load(f'{cache}/{i}.npz'); y, x = (i//4)*S, (i % 4)*S; al = o['c'][..., 3]; al = al.copy(); al[:3] = al[:, :3] = al[:, -3:] = 0; un = lambda a: a[..., :3][..., ::-1]
        ao_ = np.clip(un(o['o'])[..., :1], 0, 1); c = un(o['c'])*(.34+.66*ao_); k = al[..., None]
        # spread the colour of the leaves into the empty space, so shrinking the picture never drags dark edges in
        def spread(v):
            w = (al > .5).astype(np.float32); acc = v*w[..., None]; out = acc.copy(); ow = w.copy()
            for q in (3, 7, 15, 31, 63, 127, 255): bb = cv2.blur(acc, (q, q)).reshape(v.shape); bw = cv2.blur(w, (q, q)); z = ow <= 1e-3; out[z] = bb[z]; ow[z] = bw[z]
            return out/np.maximum(ow, 1e-3)[..., None]
        A[y:y+S, x:x+S] = np.dstack([spread(c)**(1/2.2), al]); n = un(o['n'])*2-1; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-4); n = np.dstack([n[..., 0], n[..., 1]])*.5+.5; t = un(o['t'])[..., :1]; N[y:y+S, x:x+S] = spread(np.dstack([n, t]))
    cv2.imwrite(OT+'/plants_b.webp', (A[..., [2, 1, 0, 3]]*255+.5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86]); cv2.imwrite(OT+'/plants_n.jpg', (N[..., ::-1]*255+.5).clip(0, 255).astype(np.uint8), J444)
    bg = np.array([.62, .66, .70]); v = A[..., :3]*A[..., 3:]+bg*(1-A[..., 3:]); cv2.imwrite('/tmp/plants.jpg', (v[..., ::-1]*255).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print({f: os.path.getsize(f'{OT}/{f}')//1024 for f in ('plants_b.webp', 'plants_n.jpg')}, 'KB')
