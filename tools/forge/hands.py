"""The player's gloved hand and sleeve, jointed for real: 15 finger bones, wrist, forearm twist, elbow.
One right arm is made; the left is the same arm in a mirror. MakeHuman's CC0 base mesh supplies the hand under the glove.
usage: hands.py <makehuman dir> <body.npz from trooper_body.py> <work dir> <tex dir> [glove|sleeve|all]
Hand space: wrist joint at the origin, fingers -Z, back of the hand +Y, thumb side -X (a right hand laid palm down)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
BONES = ['ua', 'fa', 'tw', 'hd'] + [f'{f}{k}' for f in 'timrp' for k in (1, 2, 3)]; PAR = [-1, 0, 1, 2] + sum([[3, 4+3*i, 5+3*i] for i in range(5)], []); IX = {b: i for i, b in enumerate(BONES)}
nz = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

class Src:
    """the bare arm, in hand space, with its joints"""
    def __init__(s, D, body):
        b = np.load(body); V = b['V0']; s.F = b['F'][b['G'] == 'body']; W = json.load(open(D+'/default_weights.mhw'))['weights']; sk = json.load(open(D+'/default.mhskel')); J = {k: V[v].mean(0) for k, v in sk['joints'].items()}; jt = lambda n, e='head': J[sk['bones'][n+'.R'][e]]
        w0 = jt('wrist'); k2, k5 = jt('finger2-1'), jt('finger5-1'); a = nz((k2+k5)/2-w0); l = k2-k5; l = nz(l-a*l.dot(a)); d = np.cross(a, l); M = np.stack([-l, d, -a]); X = lambda p: (np.asarray(p)-w0) @ M.T
        s.V = X(V); s.J = {'ua': X(jt('upperarm01')), 'fa': X(jt('lowerarm01')), 'tw': X(jt('lowerarm02')), 'hd': np.zeros(3)}; s.T = {}
        for i, f in enumerate('timrp'):
            for k in (1, 2, 3): s.J[f+str(k)] = X(jt(f'finger{i+1}-{k}')); s.T[f+str(k)] = X(jt(f'finger{i+1}-{k}', 'tail'))
        own = lambda n: 'ua' if n.startswith(('upperarm', 'shoulder', 'clavicle')) else 'fa' if n == 'lowerarm01' else 'tw' if n == 'lowerarm02' else 'hd' if n.startswith(('wrist', 'metacarpal')) else 'timrp'[int(n[6])-1]+n[8] if n.startswith('finger') else None
        s.W = np.zeros((len(V), len(BONES))); 
        for n, ws in W.items():
            if n.endswith('.R') and own(n[:-2]): q = np.array(ws); s.W[q[:, 0].astype(int), IX[own(n[:-2])]] += q[:, 1]
        # joint frames: flexion axis (curls the finger toward the palm) and spread axis
        s.flex, s.spread, s.dorsal = {}, {}, {}
        for i, f in enumerate('timrp'):
            p = [s.J[f+'1'], s.J[f+'2'], s.J[f+'3'], s.T[f+'3']]; d1, d2, d3 = nz(p[1]-p[0]), nz(p[2]-p[1]), nz(p[3]-p[2]); ax = np.cross(d1, d2)*.6 + np.cross(d2, d3)*.6 + np.array([-1., 0, 0])*(.10 if f != 't' else 0); ax = nz(ax)
            if f == 't': ax = nz(np.cross(d2, d3) + np.cross(d1, d2)*.4)
            for k, dd in zip('123', (d1, d2, d3)): x = nz(ax - dd*ax.dot(dd)); s.flex[f+k] = x; s.dorsal[f+k] = nz(np.cross(dd, x)); s.spread[f+k] = s.dorsal[f+k]
        for f in 'imrp':
            if s.dorsal[f+'1'][1] < 0: raise SystemExit('dorsal flipped '+f)

def subdiv(V, F, W, lv):
    o = obj(V, F, 1, 'main'); used = np.nonzero(W.max(0) > 1e-4)[0]
    for b in used: g = o.vertex_groups.new(name=str(b)); [g.add([int(i)], float(W[i, b]), 'REPLACE') for i in np.nonzero(W[:, b] > 1e-4)[0]]
    only(o); m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='s'); P = np.array([v.co[:] for v in o.data.vertices]); Q = np.array([list(p.vertices) for p in o.data.polygons]); w = np.zeros((len(P), W.shape[1])); nm = {g.index: int(g.name) for g in o.vertex_groups}
    for i, v in enumerate(o.data.vertices):
        for g in v.groups: w[i, nm[g.group]] = g.weight
    bpy.data.objects.remove(o); return P, Q, w/np.maximum(w.sum(1, keepdims=True), 1e-9)
def vnormals(V, F):
    n = np.zeros_like(V); f = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]) + np.cross(V[F[:, 2]]-V[F[:, 0]], V[F[:, 3]]-V[F[:, 0]])
    for c in range(4): np.add.at(n, F[:, c], f)
    return nz(n)
def neighbours(F, n):
    from scipy.sparse import csr_matrix
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); E = np.unique(np.concatenate([E, E[:, ::-1]]), axis=0); A = csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)); d = np.asarray(A.sum(1)).ravel(); return A, d
def smooth(V, A, d, k, it): 
    for _ in range(it): V = V + k[:, None]*((A @ V)/d[:, None]-V)
    return V

def params(S, P, N, W):
    """where a point sits on the hand: finger, distance along it in joints (0 knuckle .. 3 tip), angle round it (cos, sin; 0 = back)"""
    fw = np.stack([W[:, IX[f+'1']:IX[f+'1']+3].sum(1) for f in 'timrp'], 1); fi = fw.argmax(1); on = fw.max(1); s = np.zeros(len(P)); cs = np.zeros((len(P), 2)); lat = np.zeros(len(P))
    for i, f in enumerate('timrp'):
        best = np.full(len(P), 9.); pts = [S.J[f+'1'], S.J[f+'2'], S.J[f+'3'], S.T[f+'3']]
        for k in range(3):
            a, b = pts[k], pts[k+1]; L = np.linalg.norm(b-a); d = (b-a)/L; t = (P-a) @ d; tc = np.clip(t, 0 if k else -9, L if k < 2 else 9); q = P-a-d*tc[:, None]; r = np.linalg.norm(q, axis=1); m = (fi == i) & (r < best); best[m] = r[m]; s[m] = k + t[m].clip(-L, 1.5*L)/L; D, X = S.dorsal[f+str(k+1)], np.cross(d, S.dorsal[f+str(k+1)]); cs[m, 0] = (q @ D)[m]/np.maximum(r[m], 1e-6); cs[m, 1] = (q @ X)[m]/np.maximum(r[m], 1e-6)
    return fi, on, s, cs

def glove(S, lv=2):
    ax = nz(S.J['hd']-S.J['tw']); t = S.V @ ax; hw = S.W[:, 3:].sum(1) + S.W[:, 2]*(t > -.062); f = S.F[(hw[S.F] > .5).all(1)]; u = np.unique(f); re = -np.ones(len(S.V), int); re[u] = np.arange(len(u)); V, F, W = S.V[u], re[f], S.W[u]
    A, d = neighbours(F, len(V)); N = vnormals(V, F); fi, on, s, cs = params(S, V, N, W); tip = ss(1.9, 2.25, s)*(on > .5); V = smooth(V, A, d, .55*tip + .05, 14); V, F, W = subdiv(V, F, W, lv); N = vnormals(V, F)
    A, d = neighbours(F, len(V)); V = smooth(V, A, d, np.full(len(V), .4), 3); N = vnormals(V, F); fi, on, s, cs = params(S, V, N, W); V = V + N*(.0011 + .0007*tip_(on, s))[:, None]; return V, F, W
tip_ = lambda on, s: ss(1.6, 2.6, s)*(on > .5)

# ---------------------------------------------------------------- what is sewn onto it. Everything is a height (metres) and a cloth
FAB, SUE, TPR, STR, LAB, HEM, TIP = range(1, 8)
def rbx(u, v, hu, hv, r):                                              # rounded box, signed distance
    qx, qy = np.abs(u)-hu+r, np.abs(v)-hv+r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def sew(S, P, N, W):
    """P (n,3) rest surface points -> height, cloth id, stitch mask, finer relief"""
    fi, on, s, cs = params(S, P, N, W); n = len(P); h = np.zeros(n); mid = np.full(n, FAB); st = np.zeros(n); fine = np.zeros(n); x, y, z = P.T*1000; ang = np.degrees(np.arctan2(cs[:, 1], cs[:, 0])); fg = on > .5; D = np.zeros((n, 3)); fw = np.stack([W[:, IX[f+'1']:IX[f+'1']+3].sum(1) for f in 'timrp'], 1)
    D = (1-fw.sum(1))[:, None]*np.array([0, 1., 0]) + sum(fw[:, i:i+1]*S.dorsal[f+'2'] for i, f in enumerate('timrp')); back = (N*nz(D)).sum(1)                        # +1 back of the hand .. -1 palm
    seg = lambda f, k: np.linalg.norm((S.J[f+str(k+1)] if k < 3 else S.T[f+'3'])-S.J[f+str(k)])*1000
    def lay(d, ht, m, edge=1.6, stitch=None, only_=None):               # a patch from its signed distance (mm)
        nonlocal h, mid, st
        k = ss(edge, -edge*.35, d); 
        if only_ is not None: k = k*only_
        h[:] = np.maximum(h, k*ht); q = (d < 0) & (k > .3); mid[q] = m
        if stitch is not None: st[:] = np.maximum(st, np.exp(-((d+stitch)/.45)**2)*(k > .5))
    # palm: suede, with the seam to the back fabric running up the sides of the fingers
    wr = z > -4
    pl = np.where(fg, back < (.18 if True else 0), back < -.05) & (z < 14); mid[pl] = SUE; sb = np.where(fg, back-.18, back+.05); seam = np.exp(-(sb/.055)**2)*(z < 14); h -= seam*.00055; h += np.exp(-((np.abs(sb)-.13)/.06)**2)*(z < 14)*.00030; st = np.maximum(st, np.exp(-((sb-.17)/.035)**2)*(z < 12)*.9)
    # fingertip caps come over from the palm
    for i, f in enumerate('timrp'):
        q = fg & (fi == i); L = seg(f, 3); c = (s-2.52)*L; k = q & (c > 0) & (back > .1); mid[k] = SUE; e = np.exp(-(c/.7)**2)*q*(back > .1); h -= e*.0004; st = np.maximum(st, np.exp(-((c-1.6)/.45)**2)*q*(back > .1)); h += ss(0, 1.2, c)*q*.00035
        if f in 'ti': k = q & (s > 2.42) & (back < -.35); mid[k] = TIP
        # creases where the joints fold: deep on the palm side, stretch ribs on the back
        for j, w in ((1, 1.), (2, .8)):
            c = (s-j)*seg(f, 2 if j == 1 else 3); g = sum(a*np.exp(-((c-o)/b)**2) for o, a, b in ((0, 1, .7), (-2.6, .55, .6), (2.4, .5, .6))); h -= q*g*ss(.05, -.45, back)*.00085*w; rib = np.cos(c*2*np.pi/2.1)*np.exp(-(c/6.0)**2); h += q*rib*ss(.35, .75, back)*.00042*w
    # palm panels: a patch over the web of the thumb, the heel of the hand, and pads under the knuckles, all printed with grip dots
    q = (back < -.05) & (z < 6) & ~wr if False else (back < -.12) & (z < 2); xx = x; dots = np.clip(1.25-np.hypot((xx+z*.0) % 3.4-1.7, (z+(np.floor(xx/3.4) % 2)*1.7) % 3.4-1.7), 0, .6)
    for d, on_ in ((rbx((xx-15)*.97+(z+30)*.24, (z+36)*.97-(xx-15)*.24, 13.5, 27, 10), on < .5), (rbx(xx-6, z+82-.10*xx, 33, 8.5, 6), on < .62)):
        d = np.where(q & on_, d, 9); lay(d, .0010, SUE, 1.4, 1.5); fine += np.where(d < -3.2, dots*.00030, 0)
    ti1, ti2 = S.J['t2']*1000, S.J['i1']*1000; mw = (ti1*.52+ti2*.48); dw = np.linalg.norm((P*1000-mw)*np.array([1., .8, 1.]), axis=1)-23; d = np.where((back < .30) & (z < -8), dw, 9); lay(d, .0009, SUE, 1.5, 1.6); fine += np.where((d < -3.2) & (back < .1), dots*.00028, 0)
    # armour on the backs of the fingers: bars over the first bone, a shorter pad over the second
    for i, f in enumerate('timrp'):
        q = fg & (fi == i); R = 8.6 if f != 'p' else 7.4; a = ang*np.pi/180*R; L1, L2, L3 = seg(f, 1), seg(f, 2), seg(f, 3)
        if f == 't':
            c = (s-1)*L2; [lay(np.where(q, rbx(a, c-o, 6.2-.35*j, 2.9, 1.4), 9), .0021, HEM, 1.1) for j, o in enumerate((9.5, 16.4, 23.3))]; continue
        c = s*L1; o0 = L1*.56 if f != 'p' else L1*.60; [lay(np.where(q, rbx(a, c-(o0+o), (7.8 if f != 'p' else 6.4)-.25*j, 3.0, 1.5), 9), .0021, TPR, 1.2) for j, o in enumerate((-7.0, .2, 7.2) if f in 'mr' else (-6.4, .4, 7.0) if f == 'i' else (-3.6, 3.0))]
        c = (s-1)*L2; lay(np.where(q, rbx(a, c-L2*.52, 6.8 if f != 'p' else 5.6, L2*.27, 2.6), 9), .0017, TPR, 1.3); fine -= np.where(q & (np.abs(a) < 5.4) & (np.abs(c-L2*.52) < L2*.2), .5+.5*np.cos(c*2*np.pi/2.6), 0)*.00035
    # knuckle guard: four linked shells behind a raised brow
    top = back > .15; dk = np.full(n, 9.)
    for f, wd in zip('imrp', (10.2, 10.0, 9.6, 9.0)):
        o = S.J[f+'1']*1000; al = nz(S.J[f+'2']-S.J[f+'1']); la = nz(np.cross(al, S.dorsal[f+'1'])); u = (P*1000-o) @ la; v = (P*1000-o) @ al; d = rbx(u, v+4.0, wd-.6, 12.2, 5.0); d = np.where(top & (np.abs(u) < 16), d, 9); dm = np.hypot(u/wd, (v+3.0)/13); k = ss(2.1, -2.0, d); hh = k*(.0027 + .0016*np.sqrt(np.clip(1-dm*dm, 0, 1))); m = hh > h; h = np.where(m, hh, h); mid[(d < 0) & (k > .3)] = TPR; fine -= np.where(d < -2.2, np.exp(-((np.abs(u)-wd*.42)/.55)**2)*ss(6, -4, v), 0)*.0005; dk = np.minimum(dk, d)
    o = (S.J['i1']+S.J['p1'])*500; la = nz(S.J['i1']-S.J['p1']); u = (P*1000-o) @ la; c = (P*1000-o); arc = -(.0065*u*u); v = -c[:, 2]*-1; br = rbx(u, c[:, 2]-19.0-arc*-.55, 36, 3.6, 3.2); lay(np.where(top & ~fg | (top & (br < 4)), br, 9), .0021, TPR, 1.3)
    # padded back panel: quilted chevrons, framed by a seam
    c2 = c[:, 2]; pn = rbx(u-1.5, c2-45, 29.5, 20.5, 9); q = top & (z < 4) & (on < .5); ins = q & (pn < 0); fine += np.where(ins, -np.exp(-(((np.abs(u-1.5)*.62 + c2) % 8.2-4.1)/.62)**2)*.00070*ss(0, -3, pn), 0); h += np.where(q, ss(1, -3.5, pn)*.0011, 0); st = np.maximum(st, np.where(q, np.exp(-((pn+.4)/.42)**2), 0)); h -= np.where(q, np.exp(-((pn-.9)/.8)**2)*.0004, 0)
    # wrist strap with its tab and label; hem
    w = (z > 1) & (z < 40); sd = np.abs(z-20.5)-12.5; h += np.where(w, ss(1.0, -.6, sd), 0)*.0015; mid[w & (sd < 0)] = STR; st = np.maximum(st, np.where(w, np.exp(-((sd+1.6)/.42)**2), 0)); th = np.degrees(np.arctan2(x, y-(-6)))
    r = np.hypot(x, y+6); a = (th-26)*np.pi/180*30; tb = np.where((a < 0) | (np.abs(z-20.5) < 12), 0, 1); td = rbx(a+14, z-20.5, 24, 11.8, 6.5); td = np.where((np.abs(th) < 105) & w, td, 9); lay(td, .0030, STR, 1.0, 1.7); ld = np.where((np.abs(th) < 90) & w, rbx(a+15, z-20.5, 13.5, 7.6, 2.2), 9); lay(ld, .0041, LAB, .8)
    # an anchor moulded into the label
    ax_, ay = (a+15), (z-20.5); an = np.minimum.reduce([rbx(ax_, ay+.2, .7, 4.6, .3), np.abs(np.hypot(ax_, ay-(-5.2+.1))-1.35)-.55, rbx(ax_, ay+2.3, 2.7, .55, .3), np.where(ay > -.5, np.abs(np.hypot(ax_, ay-.2)-4.4)-.65, 9)]); fine += np.where(ld < -1, ss(.35, -.25, an)*.00055, 0) - np.where((ld < -.6) & (ld > -1.5), .0004, 0)
    he = (z > 40); mid[he] = HEM; fine += np.where(he, np.cos(np.arctan2(x, y+6)*46)*.00022, 0); h += np.where(z > 52, .0006, 0)
    # loose cloth: wrinkles gathering toward the wrist and the thumb's web
    q3 = P*np.array([1., 1., 1.]); wv = noise(q3*np.array([.55, .55, 1.9])+3, 95, 2)-.5; wv2 = noise(q3*np.array([1.5, 1.2, .8])+9, 120, 4)-.5; cl = np.isin(mid, (FAB, SUE)); h += np.where(cl, wv*.0011*ss(-55, -8, z) + wv2*.0006*ss(-70, -20, z) + (noise(q3, 210, 1)-.5)*.0003, 0); return h, mid, st, fine, back, fi, on, s, cs

def paint(S, P3, N3, W3, ao, geoh, tpm, mask):
    H, W_ = mask.shape; p, n, w = P3[mask], N3[mask], W3[mask]; hh, mid, st, fine, back, fi, on, s, cs = sew(S, p, n, w); k = len(p); xyz = p*1000; f1, f2, f3 = fbm(p, 26, 4), fbm(p, 110, 3, 2), fbm(p, 520, 2, 4)
    is_ = lambda *i: np.isin(mid, i); a = np.zeros((k, 3), np.float32); r = np.full(k, .85, np.float32); rel = np.zeros(k)
    C = {FAB: '#596067', SUE: '#34383b', TPR: '#1b1d20', STR: '#2a2e31', LAB: '#15171a', HEM: '#3c4247', TIP: '#565b5c'}; Rg = {FAB: .90, SUE: .82, TPR: .50, STR: .93, LAB: .46, HEM: .92, TIP: .74}
    for i, c in C.items(): q = mid == i; a[q] = hexc(c)**2.2; r[q] = Rg[i]
    # weave and grain, laid out in the plane of each finger or of the palm
    u = np.where(on > .5, np.arctan2(cs[:, 1], cs[:, 0])*8.6, xyz[:, 0]); v = np.where(on > .5, s*28, xyz[:, 2]); kn = np.abs(np.sin(u*np.pi/1.15 + (np.floor(v/.8) % 2)*np.pi/2))*np.abs(np.sin(v*np.pi/.8)); rel += np.where(is_(FAB), kn*.00013, 0); a *= np.where(is_(FAB), .80+.34*kn, 1)[:, None]
    rel += np.where(is_(SUE, TIP), (f3-.5)*.00022 + (f2-.5)*.00016, 0); lp = noise(p, 1500, 3); rel += np.where(is_(STR), (lp-.5)*.00030, 0); a *= np.where(is_(STR), .75+.5*lp, 1)[:, None]; rel += np.where(is_(TPR, LAB), (f3-.5)*.00004, 0); gr = np.cos(u*2*np.pi/1.6)*np.cos(v*2*np.pi/1.6); q = is_(TIP); rel += np.where(q, gr*.0001, 0)
    # stitches: short raised dashes sunk into their seam
    da = np.sin((u*.7+v*.9)*2*np.pi/2.7); sk = st*ss(-.35, .1, da); rel += sk*.00034 - st*.00016; a = a*(1-(sk*.75)[:, None]) + (hexc('#8d959a')**2.2)*(sk*.75)[:, None]; r += sk*.05
    # use: faded cloth, polished rubber, sand in every seam
    a *= (1+(f1-.5)*.34+(f2-.5)*.18)[:, None]; ed = ss(.0008, .0032, hh)*is_(TPR); sc = ss(.62, .80, f2*.7+f3*.4)*ed*.5; a = a*(1-sc[:, None]) + (hexc('#4a4d4e')**2.2)*sc[:, None]; r += (f2-.5)*.14; AO = ao[mask]; pit = np.clip((geoh[mask]-hh)*900, 0, 1)
    du = np.clip((1-AO)*.9 + st*.35 + ss(.52, .78, f1*.6+f2*.4)*.45 + is_(SUE)*ss(.45, .75, f1)*.30, 0, 1)*ss(.28, .62, f2*.5+f3*.5)*np.where(is_(TPR, LAB), .45, .62); a = a*(1-du[:, None]) + (hexc('#a08c69')**2.2)*(.7+.5*f3)[:, None]*du[:, None]; r = np.clip(r*(1-du)+.95*du, .1, 1); a *= (.55+.45*AO)[:, None]
    out = lambda v, d=None: (lambda z_: (z_.__setitem__(mask, v), z_)[1])(np.zeros((H, W_) + v.shape[1:], np.float32)); ht = out(hh+fine+rel)-geoh*mask; return out(a.clip(0, 1)**(1/2.2)), height2n(ht, mask, tpm), out(r)

def make_glove(S, WD, TD, SZ=2048):
    V, F, W = glove(S, 2); N = vnormals(V, F); h, mid, st, fine, back, fi, on, s, cs = sew(S, V, N, W); A, d = neighbours(F, len(V)); hs = h.copy()
    for _ in range(1): hs = hs + .35*((A @ hs)/d-hs)
    V2 = V + N*hs[:, None]; N2 = vnormals(V2, F)
    # cut the skin along the seam between palm and back, and lay both halves flat
    o = obj(V, F, 1, 'main'); fb = back[F].mean(1); fg = (on[F].mean(1) > .5); zc = V[F][:, :, 2].mean(1); side = np.where(fg, fb > .18, fb > -.05).astype(int); fe = {}
    adj, _ = neighbours(F, len(V))
    from collections import defaultdict
    em = defaultdict(list)
    for i, f in enumerate(F):
        for k in range(4): a, b = f[k], f[(k+1) % 4]; em[(min(a, b), max(a, b))].append(i)
    for _ in range(6):                                                    # tidy the line: a face goes with the majority round it
        sd = side.astype(float); acc = np.zeros(len(F)); c = np.zeros(len(F))
        for (a, b), l in em.items():
            if len(l) == 2: acc[l[0]] += sd[l[1]]; acc[l[1]] += sd[l[0]]; c[l[0]] += 1; c[l[1]] += 1
        m = acc/np.maximum(c, 1); side = np.where(m > .7, 1, np.where(m < .3, 0, side))
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    for e in bm.edges:
        l = e.link_faces; e.seam = bool(len(l) == 2 and side[l[0].index] != side[l[1].index])
    bm.to_mesh(me); bm.free(); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01, correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); a = me.attributes.new('mid', 'FLOAT', 'FACE'); a.data.foreach_set('value', [1.]*len(F)); b = me.attributes.new('part', 'INT', 'FACE'); b.data.foreach_set('value', [0]*len(F)); vi = me.attributes.new('vi', 'INT', 'POINT'); vi.data.foreach_set('value', np.arange(len(V)))
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(quad_method='FIXED'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); pack(o, .006); ar = arrays(o); lv = ar['lv']; ar['P'] = V[lv]; ar['N'] = N[lv]; tpm = density(ar, SZ); B = raster(ar, SZ, np.c_[W[lv], hs[lv]].astype(np.float32)); mask = B['mid'] > 0
    print('glove', len(F)*2, 'tris; px/mm %.2f' % (tpm/1000), 'atlas %.2f' % mask.mean())
    me = o.data; me.vertices.foreach_set('co', V2.astype(np.float32).reshape(-1)); me.update(); bk = bake(o, SZ//2, ('ao',), 64, .022); ao = cv2.resize(bk['ao'], (SZ, SZ), interpolation=cv2.INTER_LINEAR); ao = np.where(mask, ao, 1); ao = cv2.GaussianBlur(ao, (0, 0), 1.2); w3 = B['X'][..., :len(BONES)]; w3 = w3/np.maximum(w3.sum(2, keepdims=True), 1e-6)
    a, n, r = paint(S, B['P'], B['N'], w3, ao, B['X'][..., -1], tpm, mask); save('glove', TD, a, n, r, None, mask); np.savez(WD+'/glove.npz', P=V2[lv], N=N2[lv], UV=ar['UV'], W=W[lv]); preview_mat(o, 'glove', TD); return o

# ---------------------------------------------------------------- the sleeve: a loose tube of cloth, hung on the arm and let settle
def sleeve(S, na=52, nt=92, frames=64, long=1.13, wide=1.0, bend=2.6, hold=.02):
    W0, E, U = np.zeros(3), S.J['fa'], S.J['ua']; fd, ud = nz(E-W0), nz(U-E); Lf, Lu = np.linalg.norm(E), np.linalg.norm(U-E); R = .055; ts = np.linspace(.034, Lf+Lu*.93, nt); C = []
    for t in ts:
        a = E+fd*(t-Lf) if t < Lf else E+ud*(t-Lf)
        if abs(t-Lf) < R: k = (t-Lf+R)/(2*R); a = (E-fd*R)*(1-k)**2 + E*2*k*(1-k) + (E+ud*R)*k*k
        C.append(a)
    C = np.array(C); T = nz(np.gradient(C, axis=0)); up = nz(np.array([0, 1., 0])-T[0]*T[0][1]); X = []; Y = []
    for i in range(nt): up = nz(up-T[i]*up.dot(T[i])); Y.append(up); X.append(np.cross(up, T[i]))
    X, Y = np.array(X), np.array(Y); f = S.F[(S.W[S.F].sum(2) > .5).all(1)]; bv = BVHTree.FromPolygons([Vector(v) for v in S.V], [list(dict.fromkeys(q)) for q in f.tolist()]); A = np.arange(na)*2*math.pi/na; r = np.full((nt, na), np.nan)
    for i in range(nt):
        for j in range(na):
            d = X[i]*math.sin(A[j])+Y[i]*math.cos(A[j]); h = bv.ray_cast(Vector(C[i]), Vector(d), .12)
            if h[0] is not None: r[i, j] = h[3]
        b = np.isnan(r[i]); r[i][b] = np.nanmedian(r[i]) if (~b).any() else .05
    from scipy.ndimage import gaussian_filter
    r = gaussian_filter(np.minimum(r, .075), (3, 3), mode=('nearest', 'wrap')); L = ts-ts[0]; ease = .0060 + .0052*ss(.030, .085, L) + .0030*ss(.12, .22, L); rr = r+ease[:, None]
    # simulated on a straight arm: the sleeve starts too long, then its ends are pushed together and the slack folds where it lies
    F = np.array([(i*na+j, (i+1)*na+j, (i+1)*na+(j+1) % na, i*na+(j+1) % na) for i in range(nt-1) for j in range(na)]); sc = bpy.context.scene; ring_ = np.stack([np.sin(A), np.cos(A)], 1); tube = lambda R_, Z: np.concatenate([np.c_[ring_*R_[i][:, None], np.full(na, Z[i])] for i in range(nt)])
    body = obj(tube(np.r_[r[:1], r, r[-1:]][1:-1], np.r_[L[:-1], L[-1]*long+.05]), F, 1, 'main'); body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .0025; body.collision.cloth_friction = 20
    cuff = 1-ss(.028, .040, L); stretch = np.cumsum(np.r_[0, np.diff(L)*(1+(long-1)*(1-cuff[1:]))]); V = tube(rr*wide, stretch); V += np.stack([(noise(V*np.array([1, 1, 1.4])+3*k, 38, k)-.5)*(.006 if k < 2 else .002) for k in range(3)], 1)*(1-np.repeat(cuff, na))[:, None]; o = obj(V, F, 1, 'main'); o.shape_key_add(name='Basis'); k2 = o.shape_key_add(name='end'); E2 = tube(rr*wide, L)
    for n, p in enumerate(E2): k2.data[n].co = p
    k2.value = 0; k2.keyframe_insert('value', frame=1); k2.value = 1; k2.keyframe_insert('value', frame=int(frames*.62)); g = o.vertex_groups.new(name='pin')
    for i in range(nt): g.add(list(range(i*na, i*na+na)), float(max(cuff[i], ss(L[-1]-.02, L[-1]-.01, L[i]), hold)), 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = 10; q.mass = .30; q.tension_stiffness = 26; q.compression_stiffness = 22; q.shear_stiffness = 9; q.bending_stiffness = bend; q.tension_damping = 10; q.compression_damping = 10; q.bending_damping = .6; q.air_damping = 3; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1; k = c.collision_settings; k.collision_quality = 4; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = .003
    sc.gravity = (3.0, -3.0, 0); sc.frame_start = 1; sc.frame_end = frames; c.point_cache.frame_end = frames
    for fr in range(1, frames+1): sc.frame_set(fr)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); P = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).copy(); bpy.data.objects.remove(o); bpy.data.objects.remove(body)
    at = lambda M, z: np.stack([np.interp(z, L, M[:, k]) for k in range(3)], 1); z = P[:, 2].clip(0, L[-1]); P = at(C, z) + at(X, z)*P[:, :1] + at(Y, z)*P[:, 1:2]                          # back onto the bent arm
    return P, L, na, nt, Lf-ts[0], rr
def refine(P, L, na, nt, Le, rr, soft=.85):
    # ease out the grid's own zigzag, then twice as fine on a smooth curve through the settled points
    from scipy.interpolate import CubicSpline
    from scipy.ndimage import gaussian_filter1d
    G = P.reshape(nt, na, 3); k = ss(.030, .050, L)[:, None, None]; G2 = gaussian_filter1d(gaussian_filter1d(G, soft, axis=1, mode='wrap'), soft, axis=0, mode='nearest'); G = G*(1-k)+G2*k; G = CubicSpline(np.arange(nt), G, axis=0)(np.linspace(0, nt-1, nt*2-1)); g2 = np.concatenate([G, G[:, :1]], 1); G = CubicSpline(np.arange(na+1), g2, axis=1, bc_type='periodic')(np.arange(na*2)/2); nt, na = G.shape[:2]; F = np.array([(i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j) for i in range(nt-1) for j in range(na)])
    return G.reshape(-1, 3), F, np.linspace(0, L[-1], nt), na, nt, Le, np.repeat(np.repeat(rr, 2, 0)[:nt], 2, 1)
def make_sleeve(S, WD, TD, SW=1280, SH=1792):
    c = WD+'/sleeve_sim.npz'
    if os.path.exists(c) and not os.environ.get('RESIM'): q = np.load(c); q = [q['P'], q['L'], int(q['na']), int(q['nt']), float(q['Le']), q['rr']]
    else: q = sleeve(S); np.savez(c, P=q[0], L=q[1], na=q[2], nt=q[3], Le=q[4], rr=q[5])
    P, F, L, na, nt, Le, rr = refine(*q); A, d = neighbours(F, len(P)); P = smooth(P, A, d, np.full(len(P), .3), 1); N = vnormals(P, F); circ = 2*math.pi*rr.mean(1); print('sleeve', len(F)*2, 'tris, length %.3f' % L[-1])
    if np.sum(N*(P - P.reshape(nt, na, 3).mean(1).repeat(na, 0))) < 0: N = -N; F = F[:, ::-1]
    # weights: the cuff goes with the wrist, the twist fades out up the forearm, the elbow is shared
    l = np.repeat(L, na); w = np.zeros((len(P), len(BONES))); hd = .30*(1-ss(.005, .040, l)); tw = ss(Le*.62, .02, l)*(1-hd); ua = ss(Le-.050, Le+.050, l); w[:, IX['hd']] = hd; w[:, IX['tw']] = tw*(1-ua); w[:, IX['ua']] = ua; w[:, IX['fa']] = np.clip(1-w.sum(1), 0, 1)
    # one straight sheet: u round the arm (seam underneath), v up it
    q = []; uv = []
    sh = na//2 - na//8
    for i in range(nt-1):
        for j in range(na):
            u0, u1 = ((j-sh) % na)/na, ((j-sh) % na + 1)/na; v0, v1 = L[i]/L[-1], L[i+1]/L[-1]; q.append((i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j)); uv.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    q, uv = np.array(q), np.array(uv); fl = np.cross(P[q[:, 1]]-P[q[:, 0]], P[q[:, 2]]-P[q[:, 0]]); 
    if np.sum(fl*N[q[:, 0]]) < 0: q, uv = q[:, ::-1], uv[:, ::-1]
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).reshape(-1); tu = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]).reshape(-1, 2)
    # occlusion inside the folds, from the settled cloth
    o = obj(P, F, 1, 'main'); bv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); rng = np.random.default_rng(3); dirs = nz(rng.normal(size=(40, 3))); ao = np.zeros(len(P))
    for i in range(len(P)):
        n = N[i]; D_ = nz(np.where((dirs @ n)[:, None] < 0, -dirs, dirs)+n*.35); p = Vector(P[i]+n*.0012); ao[i] = 1-sum(1 for e in D_ if bv.ray_cast(p, Vector(e), .035)[0] is not None)/len(D_)
    G = ao.reshape(nt, na); G = np.roll(G, -sh, 1); aoT = cv2.resize(np.c_[G[:, -3:], G, G[:, :3]].astype(np.float32), None, fx=SW/na, fy=SH/nt, interpolation=cv2.INTER_CUBIC); c = int(3*SW/na); aoT = np.clip(aoT[:, c:c+SW], 0, 1)
    # paint, in metres on the flat cloth
    U, Vv = np.meshgrid((np.arange(SW)+.5)/SW, (np.arange(SH)+.5)/SH); y = Vv*L[-1]; cr = np.interp(y[:, 0], L, circ)[:, None]; x = (U-.5)*cr; th = U*2*math.pi; Pc = np.stack([np.cos(th)*.052, np.sin(th)*.052, y*1.0], -1)
    a, b, c_, d_ = [hexc(h)**2.2 for h in ("#4d5861", "#363f48", "#66717a", "#20262b")]; warp = np.stack([fbm(Pc, 14, 3, 1), fbm(Pc+7, 14, 3, 3), fbm(Pc+13, 14, 3, 5)], -1)-.5; Q = (Pc+warp*.055)*np.array([1., 1., 1.7]); c1, c2, c3, c4 = fbm(Q, 13, 2, 0), fbm(Q+4, 20, 3, 2), fbm(Q+9, 30, 3, 4), fbm(Q*np.array([1, 1, .45])+15, 46, 2, 1)
    col = np.ones((SH, SW, 3), np.float32)*a; mix = lambda A_, B_, k: A_*(1-k[..., None])+B_*k[..., None]; col = mix(col, b, ss(.50, .53, c1)); col = mix(col, c_, ss(.545, .565, c2)); col = mix(col, d_, ss(.60, .617, c3)); col = mix(col, d_*.9, ss(.63, .645, c4)*.8)
    f1, f2, f3 = fbm(Pc, 24, 4), fbm(Pc, 100, 3, 2), fbm(Pc, 420, 2, 4); X_, Y_ = x*1000, y*1000; h = np.zeros((SH, SW), np.float32); st = np.zeros_like(h)
    tws = np.sin((X_+Y_)*2*np.pi/1.25); h += tws*.000035; col *= (1+tws*.07)[..., None]; rip = np.maximum(np.exp(-((X_ % 6.2-3.1)/.32)**2), np.exp(-((Y_ % 6.2-3.1)/.32)**2)); h += rip*.00010; col *= (1+rip*.06)[..., None]
    sm = np.abs(np.minimum(np.abs(X_ - cr*1000*.5), np.abs(X_ + cr*1000*.5))-5.5); st = np.maximum(st, np.exp(-(sm/.45)**2)); h -= np.exp(-((np.abs(X_)-cr*500)/.8)**2)*.0006                 # the felled seam underneath
    for y0 in (2.4, 31.0, 34.0): st = np.maximum(st, np.exp(-((Y_-y0)/.42)**2))
    h += ss(34.8, 33.8, Y_)*.0005; tab = rbx(X_-4, Y_-17, 30, 11.5, 5); h += ss(.6, -.8, tab)*.0011; st = np.maximum(st, np.exp(-((tab+1.7)/.42)**2)); da = ss(-.3, .1, np.sin((X_*.8+Y_*.9)*2*np.pi/2.6)); sk = st*da; h += sk*.0002 - st*.00012; col = mix(col, hexc('#59636b')**2.2, sk*.7)
    h += (f2-.5)*.00035; col *= (1+(f1-.5)*.36+(f2-.5)*.18)[..., None]; hi = ss(.55, .95, aoT)*ss(.50, .72, f2*.6+f3*.4); col = mix(col, col*1.35+.01, hi*.35); du = np.clip(ss(.52, .80, f1*.6+f2*.4)*.45 + (1-aoT)*.18, 0, 1)*ss(.30, .65, f3*.6+f2*.4); col = mix(col, hexc('#a08f72')**2.2*(.8+.4*f3[..., None]), du*.34); col *= (.42+.58*aoT)[..., None]
    r = np.clip(.92+(f2-.5)*.08, 0, 1); m = np.ones((SH, SW), bool); hx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8/(cr/SW); hy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8/(L[-1]/SH); l_ = np.sqrt(hx*hx+hy*hy+1); aniso = (cr/SW)/(L[-1]/SH); n = np.dstack([-hx/l_, hy/l_]).astype(np.float32)
    save('sleeve', TD, col.clip(0, 1)**(1/2.2), n, r.astype(np.float32), None, m); np.savez(WD+'/sleeve.npz', P=P[t], N=N[t], UV=tu, W=w[t]); setuv_ = np.concatenate([uv, uv])[:0]; o.data.uv_layers.new(name='UVMap'); me = o.data; lu = {}
    for (a4, b4) in zip(q, uv): lu[tuple(sorted(a4))] = dict(zip(a4.tolist(), b4.tolist()))
    ua_ = []
    for p in me.polygons: k = lu[tuple(sorted(p.vertices))]; ua_ += [(k[v][0], 1-k[v][1]) for v in p.vertices]
    setuv(o, ua_); preview_mat(o, 'sleeve', TD); return o, P, F

if __name__ == '__main__':
    D, BODY, WD, TD = sys.argv[1:5]; what = sys.argv[5] if len(sys.argv) > 5 else 'all'; os.makedirs(WD, exist_ok=True); reset(); S = Src(D, BODY)
    json.dump(dict(bones=BONES, parent=PAR, rest={k: v.round(5).tolist() for k, v in S.J.items()}, tail={k: v.round(5).tolist() for k, v in S.T.items()}, flex={k: v.round(5).tolist() for k, v in S.flex.items()}, spread={k: v.round(5).tolist() for k, v in S.spread.items()}), open(WD+'/rig.json', 'w'))
    if what in ('sleeve', 'all'): o, P, F = make_sleeve(S, WD, TD); shoot('/tmp/sleeve.jpg', [((.02, 0, .16), 90, 10, .62), ((.02, 0, .16), -90, 20, .62), ((0, 0, .16), 0, 85, .62), ((0, 0, .16), 0, -85, .62)], (960, 700), 16)
    if what in ('glove', 'all'): reset(); o = make_glove(S, WD, TD); shoot('/tmp/glove.jpg', [((-.01, 0, -.085), 30, 55, .36), ((-.01, 0, -.085), 200, -50, .36), ((0, 0, -.09), -95, 12, .36), ((-.01, .01, -.10), 10, 40, .22)], (960, 760), 24)
