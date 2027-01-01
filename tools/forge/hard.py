"""Hard things made of plates, beams, pipes and bolts, without a modelling program: every edge is broken the way a real one is, every corner knows how worn it is (wear) and how much light gets to it
(ao.c works that out), and the whole lot goes out as one file for tools/forge/wrap.mjs. Metres, y up. A thing (Thing) is a pile of triangles by material, with a stack of frames to build in."""
import numpy as np, math, struct, subprocess, os, contextlib
PI = math.pi; TAU = 2*PI; V = lambda *a: np.array(a, float); HERE = os.path.dirname(os.path.abspath(__file__))
def norm(v): v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v/np.maximum(n, 1e-12)
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def R(ax, a): c, s = math.cos(a), math.sin(a); m = np.eye(4); i = 'xyz'.index(ax); j, k = (i+1) % 3, (i+2) % 3; m[j, j] = m[k, k] = c; m[j, k] = -s; m[k, j] = s; return m
def S(x, y=None, z=None): m = np.eye(4); m[0, 0] = x; m[1, 1] = x if y is None else y; m[2, 2] = x if z is None else z; return m
def frame(p, z, up=(0, 1, 0)):
    """a frame that stands at p and looks along z"""
    z = norm(z); up = V(*up); x = np.cross(up, z); x = np.cross((1, 0, 0), z) if np.linalg.norm(x) < 1e-4 else x; x = norm(x); y = np.cross(z, x); m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = p; return m
def ears(p):
    """a flat outline cut into triangles"""
    p = [tuple(q) for q in p]; n = len(p); ar = sum(p[i][0]*p[(i+1) % n][1]-p[(i+1) % n][0]*p[i][1] for i in range(n)); ix = list(range(n)) if ar > 0 else list(range(n))[::-1]; out = []
    cr = lambda a, b, c: (p[b][0]-p[a][0])*(p[c][1]-p[a][1])-(p[b][1]-p[a][1])*(p[c][0]-p[a][0])
    while len(ix) > 3:
        for k in range(len(ix)):
            a, b, c = ix[k-1], ix[k], ix[(k+1) % len(ix)]
            if cr(a, b, c) <= 1e-12 or any(cr(a, b, q) >= -1e-12 and cr(b, c, q) >= -1e-12 and cr(c, a, q) >= -1e-12 for q in ix if q not in (a, b, c)): continue
            out.append((a, b, c)); ix.pop(k); break
        else: break
    return out+[tuple(ix)] if len(ix) == 3 else out, ar > 0
class Thing:
    def __init__(s): s.g = {}; s.f = [np.eye(4)]; s.cut = .9
    @contextlib.contextmanager
    def at(s, *m):
        k = s.f[-1]
        for q in m: k = k@q
        s.f.append(k)
        try: yield s
        finally: s.f.pop()
    def tri(s, mat, P, N, I, W=0., U=None):
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3); I = np.asarray(I, int).reshape(-1, 3); M = s.f[-1]; A = M[:3, :3]; W = np.broadcast_to(np.asarray(W, float), (len(P),)).copy(); U = np.zeros((len(P), 2)) if U is None else np.asarray(U, float)
        if np.linalg.det(A) < 0: I = I[:, ::-1]
        s.g.setdefault(mat, []).append((P@A.T+M[:3, 3], norm(N@np.linalg.inv(A)), U, W, I)); return s
    # ------------------------------------------------------------------ plates and boxes
    def box(s, mat, x0, x1, y0, y1, z0, z1, ed=.008, sub=None, skip=''):
        """ed: how much is taken off the edges. skip: sides nobody will ever see (x X y Y z Z)"""
        lo = V(min(x0, x1), min(y0, y1), min(z0, z1)); hi = V(max(x0, x1), max(y0, y1), max(z0, z1)); d = hi-lo; b = min(ed, *(d*.33)); sub = sub or 2.4; P, N, W, I = [], [], [], []
        def put(p, n, w): P.append(p); N.append(n); W.append(w); return len(P)-1
        for ax in range(3):
            j, k = (ax+1) % 3, (ax+2) % 3; nj = max(1, min(40, math.ceil(d[j]/sub))); nk = max(1, min(40, math.ceil(d[k]/sub)))
            for sg in (0, 1):
                if 'xyzXYZ'[ax+3*sg] in skip: continue
                n = np.zeros(3); n[ax] = 1 if sg else -1; base = len(P)
                for v in range(nk+1):
                    for u in range(nj+1): p = np.zeros(3); p[ax] = hi[ax] if sg else lo[ax]; p[j] = lo[j]+b+(d[j]-2*b)*u/nj; p[k] = lo[k]+b+(d[k]-2*b)*v/nk; put(p, n, 0)
                for v in range(nk):
                    for u in range(nj): a = base+v*(nj+1)+u; q = [a, a+1, a+nj+2, a+nj+1]; I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if sg else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
        if b > 0:
            for ax in range(3):                                                 # the twelve edges
                j, k = (ax+1) % 3, (ax+2) % 3
                for sj in (0, 1):
                    for sk in (0, 1):
                        if 'xyzXYZ'[j+3*sj] in skip or 'xyzXYZ'[k+3*sk] in skip: continue
                        nj_ = np.zeros(3); nj_[j] = 1 if sj else -1; nk_ = np.zeros(3); nk_[k] = 1 if sk else -1; q = []
                        for e in (0, 1):
                            p = np.zeros(3); p[ax] = hi[ax]-b if e else lo[ax]+b; a = p.copy(); a[j] = hi[j] if sj else lo[j]; a[k] = hi[k]-b if sk else lo[k]+b; c = p.copy(); c[k] = hi[k] if sk else lo[k]; c[j] = hi[j]-b if sj else lo[j]+b; q += [put(a, nj_, 1), put(c, nk_, 1)]
                        f = [(q[0], q[1], q[3]), (q[0], q[3], q[2])]; c = np.cross(P[q[1]]-P[q[0]], P[q[3]]-P[q[0]]); I += f if np.dot(c, nj_+nk_) > 0 else [t[::-1] for t in f]
            for c in range(8):
                sg = [(c >> i) & 1 for i in range(3)]
                if any('xyzXYZ'[i+3*sg[i]] in skip for i in range(3)): continue
                q = []
                for i in range(3): p = V(*[(hi[m] if sg[m] else lo[m]) if m == i else (hi[m]-b if sg[m] else lo[m]+b) for m in range(3)]); n = np.zeros(3); n[i] = 1 if sg[i] else -1; q.append(put(p, n, 1))
                I.append(tuple(q) if sum(sg) % 2 else tuple(q[::-1]))
        return s.tri(mat, P, N, I, W)
    def c(s, mat, x, y, z, w, h, d, **k): return s.box(mat, x-w/2, x+w/2, y-h/2, y+h/2, z-d/2, z+d/2, **k)
    def beam(s, mat, a, b, w, h=None, up=(0, 1, 0), **k):
        """a square tube from a to b: w across, h the other way"""
        a, b = V(*a), V(*b); L = np.linalg.norm(b-a)
        with s.at(frame(a, b-a, up)): return s.box(mat, -w/2, w/2, -(h or w)/2, (h or w)/2, 0, L, **k)
    def ibeam(s, mat, a, b, h, w, tf=.02, tw=.014, up=(0, 1, 0), b_=.004):
        a, b = V(*a), V(*b); L = np.linalg.norm(b-a)
        with s.at(frame(a, b-a, up)): s.box(mat, -w/2, w/2, h/2-tf, h/2, 0, L, ed=b_); s.box(mat, -w/2, w/2, -h/2, -h/2+tf, 0, L, ed=b_); s.box(mat, -tw/2, tw/2, -h/2+tf, h/2-tf, 0, L, ed=0, skip='yY')
        return s
    def chan(s, mat, a, b, h, w, t=.014, up=(0, 1, 0), b_=.004):
        a, b = V(*a), V(*b); L = np.linalg.norm(b-a)
        with s.at(frame(a, b-a, up)): s.box(mat, 0, w, h/2-t, h/2, 0, L, ed=b_); s.box(mat, 0, w, -h/2, -h/2+t, 0, L, ed=b_); s.box(mat, 0, t, -h/2+t, h/2-t, 0, L, ed=0, skip='yY')
        return s
    def slab(s, mat, poly, t, ed=.006, m=None):
        """an outline in x and y, t thick along z (from 0)"""
        q = [V(*p) for p in poly]; n = len(q); tr, ccw = ears(q); q = q if ccw else q[::-1]; tr = ears(q)[0]; P, N, W, I = [], [], [], []; e = [norm(q[(i+1) % n]-q[i]) for i in range(n)]; out = [V(d[1], -d[0]) for d in e]; b = min(ed, t*.3)
        ins = [q[i]-(out[i-1]+out[i])*b/max(.3, 1+np.dot(out[i-1], out[i])) for i in range(n)]
        for z, sg in ((0, -1), (t, 1)):
            o = len(P)
            for p in ins: P.append((*p, z)); N.append((0, 0, sg)); W.append(0)
            I += [(o+a_, o+b_, o+c_) if sg > 0 else (o+a_, o+c_, o+b_) for a_, b_, c_ in tr]
        for i in range(n):
            j = (i+1) % n; o = len(P); nn = (*out[i], 0)
            for p, z in ((q[i], b), (q[j], b), (q[j], t-b), (q[i], t-b)): P.append((*p, z)); N.append(nn); W.append(.6)
            I += [(o, o+1, o+2), (o, o+2, o+3)]
            for z, zz, sg in ((0, b, -1), (t, t-b, 1)):
                o = len(P); P += [(*ins[i], z), (*ins[j], z), (*q[j], zz), (*q[i], zz)]; N += [(0, 0, sg), (0, 0, sg), nn, nn]; W += [1]*4; I += [(o, o+2, o+1), (o, o+3, o+2)] if sg > 0 else [(o, o+1, o+2), (o, o+2, o+3)]
        P, N, I = np.array(P), np.array(N, float), np.array(I); c = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); fl = np.einsum('ij,ij->i', c, N[I].mean(1)) < 0; I[fl] = I[fl][:, ::-1]
        if m is not None:
            with s.at(m): return s.tri(mat, P, N, I, W)
        return s.tri(mat, P, N, I, W)
    # ------------------------------------------------------------------ round things
    def lathe(s, mat, prof, n=16, m=None, a0=0., a1=TAU, hard=35, wear=None):
        """prof: (radius, height) upwards, turned about y; where the outline bends more than `hard` degrees there is an edge"""
        p = [V(*q) for q in prof]; d = [norm(p[i+1]-p[i]) for i in range(len(p)-1)]; nn = [V(q[1], -q[0]) for q in d]; P, N, W, U, I = [], [], [], [], []; full = abs(a1-a0-TAU) < 1e-6; rows = []; L = 0
        for i in range(len(d)):
            a, b = nn[i], nn[i]
            if i and np.dot(nn[i-1], nn[i]) > math.cos(math.radians(hard)): a = norm(nn[i-1]+nn[i])
            if i < len(d)-1 and np.dot(nn[i+1], nn[i]) > math.cos(math.radians(hard)): b = norm(nn[i+1]+nn[i])
            sa = i and np.dot(nn[i-1], nn[i]) < .82; sb = i < len(d)-1 and np.dot(nn[i+1], nn[i]) < .82; l = np.linalg.norm(p[i+1]-p[i]); rows.append((p[i], a, .8 if sa else 0, p[i+1], b, .8 if sb else 0, L, L+l)); L += l
        for p0, n0, w0, p1, n1, w1, l0, l1 in rows:
            o = len(P)
            for k in range(n+1):
                a = a0+(a1-a0)*k/n; c_, s_ = math.cos(a), math.sin(a)
                for q, nq, w, l in ((p0, n0, w0, l0), (p1, n1, w1, l1)): P.append((q[0]*c_, q[1], q[0]*s_)); N.append((nq[0]*c_, nq[1], nq[0]*s_)); W.append(w if wear is None else wear); U.append((k/n, l))
            for k in range(n):
                a = o+k*2
                if p0[0] > 1e-6: I.append((a, a+1, a+2))
                if p1[0] > 1e-6: I.append((a+2, a+1, a+3))
        if m is not None:
            with s.at(m): return s.tri(mat, P, N, I, W, U)
        return s.tri(mat, P, N, I, W, U)
    def rod(s, mat, a, b, r, n=10, r1=None, cap=True, bev=None):
        a, b = V(*a), V(*b); L = np.linalg.norm(b-a); r1 = r if r1 is None else r1; e = min(r*.22, L*.2) if bev is None else bev; pr = ([(0, 0), (r-e, 0), (r, e)] if cap else [(r, 0)])+([(r1, L-e), (r1-e, L), (0, L)] if cap else [(r1, L)]); return s.lathe(mat, pr, n, frame(a, b-a)@R('x', PI/2))
    def pipe(s, mat, pts, r, n=8, close=False, cap=True, wear=0.):
        """a bent pipe, rope or cable through these points"""
        p = np.array(pts, float); m = len(p); t = np.array([norm((p[(i+1) % m] if i < m-1 or close else p[i])-(p[i-1] if i or close else p[i])) for i in range(m)]); u = np.cross(t[0], (0, 1, 0)); u = np.cross(t[0], (1, 0, 0)) if np.linalg.norm(u) < 1e-3 else u; u = norm(u); P, N, I, U = [], [], [], []; l = 0
        for i in range(m+(1 if close else 0)):
            j = i % m; u = norm(u-t[j]*np.dot(u, t[j])); v = np.cross(t[j], u); l += np.linalg.norm(p[j]-p[j-1]) if i else 0; k = 1.
            if 0 < i < m-1: c = np.dot(norm(p[i+1]-p[i]), norm(p[i]-p[i-1])); k = min(1.4, 1/max(.5, math.sqrt((1+c)/2)))
            for a in range(n+1): q = TAU*a/n; d = u*math.cos(q)+v*math.sin(q); P.append(p[j]+d*r*k); N.append(d); U.append((a/n, l))
        rows = m+(1 if close else 0)
        for i in range(rows-1):
            for a in range(n): q = i*(n+1)+a; I += [(q, q+1, q+n+1), (q+1, q+n+2, q+n+1)]
        P, N, I = np.array(P), np.array(N), np.array(I); c = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); fl = np.einsum('ij,ij->i', c, N[I].mean(1)) < 0; I[fl] = I[fl][:, ::-1]; s.tri(mat, P, N, I, wear, U)
        if cap and not close:
            for i, sg in ((0, -1), (m-1, 1)): o = [p[i]]+[P[i*(n+1)+a] for a in range(n)]; f = [(0, 1+a, 1+(a+1) % n) for a in range(n)]; c = np.cross(o[1]-o[0], o[2]-o[0]); f = f if np.dot(c, t[i]*sg) > 0 else [q[::-1] for q in f]; s.tri(mat, o, [t[i]*sg]*(n+1), f, wear)
        return s
    def sag(s, mat, a, b, r, drop, n=10, k=6):
        a, b = V(*a), V(*b); return s.pipe(mat, [a+(b-a)*i/n-V(0, drop*4*(i/n)*(1-i/n), 0) for i in range(n+1)], r, k, cap=False)
    def ring(s, mat, c, ax, R_, r, n=20, k=8, a0=0., a1=TAU):
        m = frame(c, ax); full = abs(a1-a0-TAU) < 1e-6; p = [(m@V(math.cos(a)*R_, math.sin(a)*R_, 0, 1))[:3] for a in np.linspace(a0, a1, n+1)[:-1 if full else None]]; return s.pipe(mat, p, r, k, close=full)
    def bolt(s, mat, p, d, r=.018, h=.014, n=6, spin=0.):
        m = frame(V(*p), V(*d)); P, N, I = [], [], []; q = [(math.cos(TAU*i/n+spin)*r, math.sin(TAU*i/n+spin)*r) for i in range(n)]
        for i in range(n): a, b = q[i], q[(i+1) % n]; o = len(P); nn = norm(V(a[0]+b[0], a[1]+b[1], 0)); P += [(*a, 0), (*b, 0), (*b, h), (*a, h)]; N += [nn]*4; I += [(o, o+1, o+2), (o, o+2, o+3)]
        o = len(P); P += [(*a, h) for a in q]; N += [(0, 0, 1)]*n; I += [(o, o+i, o+i+1) for i in range(1, n-1)]
        with s.at(m): return s.tri(mat, P, N, I, .55)
    def bolts(s, mat, a, b, n, d, **k):
        a, b = V(*a), V(*b)
        for i in range(n): s.bolt(mat, a+(b-a)*(i/(n-1) if n > 1 else .5), d, spin=i*1.7, **k)
        return s
    # ------------------------------------------------------------------ what people climb about on
    def rail(s, mat, pts, h=1.08, step=1.5, toe=True, r=.021, n=8, mid=(.55,), ends=True):
        p = [V(*q) for q in pts]
        for y in (*[h*m for m in mid], h): s.pipe(mat, [q+V(0, y, 0) for q in p], r if y == h else r*.8, n)
        for i in range(len(p)-1):
            a, b = p[i], p[i+1]; L = np.linalg.norm(b-a); k = max(1, round(L/step))
            for j in range(k+(1 if i == len(p)-2 else 0)): q = a+(b-a)*j/k; s.rod(mat, q, q+V(0, h, 0), r*.95, n, cap=False); s.c(mat, q[0], q[1]+.006, q[2], .09, .012, .09, ed=.003)
            if toe: s.beam(mat, a+V(0, .06, 0), b+V(0, .06, 0), .006, .10, ed=0)
        return s
    def ladder(s, mat, p, h, d, w=.46, cage=True, step=.30, off=.18):
        """up from p; d: which way its back is, towards the wall"""
        with s.at(frame(V(*p), V(*d))):
            for e in (-1, 1): s.box(mat, e*w/2-.006, e*w/2+.006, 0, h+(1.05 if cage else 0), -.033, .033, ed=.002)
            for i in range(int(h/step)): s.rod(mat, (-w/2, .15+i*step, 0), (w/2, .15+i*step, 0), .0125, 6, cap=False)
            y = .5
            while y < h: 
                for e in (-1, 1): s.box(mat, e*w/2-.004, e*w/2+.004, y-.03, y+.03, .03, off, ed=0)
                y += 2.4
            if cage and h > 3:
                ys = list(np.arange(2.3, h+1.0, .92)); A = np.linspace(-.12*PI, 1.12*PI, 11); q = [(math.cos(a)*.37, -.20-math.sin(a)*.40+.02) for a in A]
                for y in ys:
                    for i in range(10): s.beam(mat, (q[i][0], y, q[i][1]), (q[i+1][0], y, q[i+1][1]), .006, .05, ed=0)
                for i in (1, 3, 5, 7, 9): s.beam(mat, (q[i][0], ys[0]-.03, q[i][1]), (q[i][0], ys[-1]+.03, q[i][1]), .045, .006, up=(0, 0, 1) if i != 5 else (1, 0, 0), ed=0)
        return s
    def stairs(s, mat, grate, a, b, w=.8, rails=(1, 1), h=1.0):
        """a flight from a to b (b higher), w wide"""
        a, b = V(*a), V(*b); d = b-a; r = d[1]; f = norm(V(d[0], 0, d[2])); sd = np.cross((0, 1, 0), f); n = max(2, round(r/.205)); run = math.hypot(d[0], d[2])/n
        for e in (-1, 1): s.chan(mat, a+sd*e*w/2-V(0, .02, 0), b+sd*e*w/2-V(0, .02, 0), .22, .05*e if False else .05, .008, up=(0, 1, 0))
        for i in range(n): 
            with s.at(frame(a+f*(run*(i+.5))+V(0, r*(i+.72)/n, 0), f)): s.box(grate, -w/2+.02, w/2-.02, -.015, .015, -run*.55, run*.55, ed=0); s.box(mat, -w/2+.02, w/2-.02, -.03, .02, -run*.55-.004, -run*.55+.01, ed=0)
        for e, on in zip((-1, 1), rails):
            if on:
                o = sd*e*(w/2+.02); s.pipe(mat, [a+o+V(0, h, 0), b+o+V(0, h, 0)], .021, 8); s.pipe(mat, [a+o+V(0, h*.52, 0), b+o+V(0, h*.52, 0)], .017, 8); k = max(1, round(np.linalg.norm(d)/1.6))
                for j in range(k+1): q = a+d*j/k+o; s.rod(mat, q-V(0, .1, 0), q+V(0, h, 0), .02, 8, cap=False)
        return s
    def deck(s, mat, grate, x0, x1, z0, z1, y, t=.16, step=1.4):
        """a floor of open grating on a frame of channels; y is where one stands"""
        s.box(grate, x0+.02, x1-.02, y-.035, y, z0+.02, z1-.02, ed=0, sub=9); yy = y-t/2-.005
        for z, u in ((z0, 1), (z1, -1)): s.box(mat, x0, x1, y-t, y+.004, z-.006+(0 if u > 0 else 0), z+.006, ed=0); s.box(mat, x0, x1, y-t, y-t+.012, z, z+u*.06, ed=0)
        for x, u in ((x0, 1), (x1, -1)): s.box(mat, x-.006, x+.006, y-t, y+.004, z0, z1, ed=0); s.box(mat, x, x+u*.06, y-t, y-t+.012, z0, z1, ed=0)
        L = x1-x0 >= z1-z0; a0, a1 = (x0, x1) if L else (z0, z1); n = max(1, round((a1-a0)/step))
        for i in range(1, n): a = a0+(a1-a0)*i/n; (s.ibeam(mat, (a, yy-.01, z0), (a, yy-.01, z1), t-.05, .07, .008, .006, b_=0) if L else s.ibeam(mat, (x0, yy-.01, a), (x1, yy-.01, a), t-.05, .07, .008, .006, b_=0))
        return s
    def flood(s, p, d, k=1., body='P_dark', lamp='P_cold', yoke=True):
        """a floodlight: a cast body with fins, a hood, its glass, the yoke it hangs in"""
        with s.at(frame(V(*p), V(*d)), S(k)):
            s.box(body, -.23, .23, -.17, .17, -.10, .03, ed=.02); s.box(body, -.25, .25, -.19, .19, .02, .055, ed=.01); s.box(lamp, -.215, .215, -.155, .155, .05, .062, ed=0, skip='xXyYz')
            for i in range(9): s.box(body, -.20+i*.05-.005, -.20+i*.05+.005, -.15, .15, -.17, -.09, ed=0)
            s.box(body, -.25, .25, .185, .20, .03, .16, ed=.003)
            if yoke: s.beam('P_steel', (-.27, 0, -.03), (-.27, .30, -.03), .01, .05, ed=0); s.beam('P_steel', (.27, 0, -.03), (.27, .30, -.03), .01, .05, ed=0); s.beam('P_steel', (-.275, .30, -.03), (.275, .30, -.03), .05, .01, ed=0)
        return s
    def tyre(s, mat, rim, R_, w, r0, m, lug=26, n=36, depth=.03, deep=.35):
        """a big tyre with lugs, on its rim; it turns about z"""
        with s.at(m, R('x', PI/2)):
            h = w/2; e = min(.09, R_*.16); s.lathe(mat, [(r0, -h*.86), (r0+.03, -h*.96), (R_*.80, -h), (R_-e, -h*.96), (R_-depth, -h*.80), (R_-depth, h*.80), (R_-e, h*.96), (R_*.80, h), (r0+.03, h*.96), (r0, h*.86)], n, hard=50, wear=0)
            for i in range(lug):
                for e_ in (-1, 1):
                    a = TAU*(i+(.5 if e_ > 0 else 0))/lug
                    with s.at(R('y', a), T(R_-depth, 0, 0), R('x', e_*.42)): s.box(mat, -.01, depth, *sorted((e_*.02, e_*h*.98)), -R_*.052, R_*.052, ed=.006)
            s.lathe(rim, [(r0*.98, -h*.84), (r0*1.04, -h*.88), (r0*1.04, -h*.80), (r0*.90, -h*.74), (r0*.86, h*.2), (r0*.62, h*(.9-deep*1.6)), (r0*.34, h*(.9-deep*1.4)), (0, h*(.9-deep*1.4))], 24, hard=30); s.lathe(rim, [(r0*.86, h*.2), (r0*.90, h*.74), (r0*1.04, h*.80), (r0*1.04, h*.88), (r0*.98, h*.84), (r0*.90, h*.70)], 24, hard=30)
            s.lathe(rim, [(r0*.30, h*(.9-deep*1.4)-.01), (r0*.30, h*.62), (r0*.24, h*.72), (0, h*.72)], 14)
            for i in range(10): a = TAU*i/10; s.bolt('P_steel', (math.cos(a)*r0*.46, h*(.9-deep*1.5)+.01, math.sin(a)*r0*.46), (0, 1, 0), r=.022, h=.03)
        return s
    def put(s, o, *m):
        """another thing, here"""
        k = s.f[-1]
        for q in m: k = k@q
        with s.at():
            s.f[-1] = k
            for mat, l in o.g.items():
                for P, N, U, W, I in l: s.tri(mat, P, N, I, W, U)
        return s
    # ------------------------------------------------------------------ out
    def count(s): return sum(len(c[4]) for l in s.g.values() for c in l)
    def merged(s):
        out = {}
        for mat, l in s.g.items(): o = 0; Is = []; [Is.append(c[4]+o) or (o := o+len(c[0])) for c in l]; out[mat] = [np.concatenate([c[i] for c in l]) for i in range(4)]+[np.concatenate(Is)]
        return out
    def save(s, f, lods=(1,), dist=(40,), ao=2.5, floor=True, rays=72, err=.02, more=()):
        """lods: shares of its triangles (or other things: more), dist: from how far off the next one will do"""
        sets = []
        for t in (s, *more):
            g = t.merged(); P = np.concatenate([v[0] for v in g.values()]); N = np.concatenate([v[1] for v in g.values()]); I = []; o = 0
            for v in g.values(): I.append(v[4]+o); o += len(v[0])
            A = shade(P, N, np.concatenate(I), ao, floor, rays); o = 0; q = {}
            for m, v in g.items(): n = len(v[0]); q[m] = (v[0], v[1], v[2], np.stack([A[o:o+n], v[3]], 1), v[4]); o += n
            sets.append(q)
        with open(f, 'wb') as h:
            h.write(struct.pack('<4sI', b'HARD', len(sets)))
            for q in sets:
                h.write(struct.pack('<I', len(q)))
                for m, (P, N, U, A, I) in q.items(): b = m.encode(); h.write(struct.pack('<I', len(b))+b+b'\0'*(-len(b) % 4)+struct.pack('<II', len(P), len(I))); h.write(P.astype('<f4').tobytes()+N.astype('<f4').tobytes()+U.astype('<f4').tobytes()+A.astype('<f4').tobytes()+I.astype('<u4').tobytes())
        import json; json.dump({'lods': list(lods), 'dist': list(dist), 'err': err, 'more': len(more)}, open(f+'.json', 'w')); print(f'{os.path.basename(f):24s} {s.count():7d} triangles, {len(s.g)} materials', *[f'+{t.count()}' for t in more]); return s
def shade(P, N, I, far, floor, rays):
    exe = '/tmp/betamax/ao_'; src = os.path.join(HERE, 'ao.c')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): os.makedirs('/tmp/betamax', exist_ok=True); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-o', exe, src, '-lm'])
    p = subprocess.run([exe, str(len(P)), str(len(I)), str(far), str(P[:, 1].min()-.02 if floor is True else floor if floor is not False else -1e9), str(rays)], input=P.astype('<f4').tobytes()+N.astype('<f4').tobytes()+I.astype('<u4').tobytes(), stdout=subprocess.PIPE, check=True); return np.frombuffer(p.stdout, '<f4').astype(float)
