"""Finds how two hands hold the rifle and the pistol, and how the left one works a magazine and the bolt release.
The palm settles on the surface, and every finger curls, base first, until each of its three bones rests on something; thousands of
small shifts of the hand are tried and the best kept (compiled: pip install numba). Left hands are solved as right hands in a mirror.
usage: hold.py <work dir with rig.json, glove.npz> <geometry dir from dump.mjs> src/grips.json [name ...]
names: m7 (safe, trig, pull) m7_fore k_fore m7_mag m7_bolt  p (safe, trig, pull) p_sup p_mag p_push  a_fore  s_bolt s_lift  c_pole c_rung
what they are modelled on: photographs and manuals, listed in tools/forge/HOLDS.md"""
import sys, os, json, math, numpy as np
from collections import Counter
from scipy.ndimage import binary_dilation, binary_fill_holes, distance_transform_edt, gaussian_filter, label
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import numba as nb
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(HERE+'/grip.py').read().split('#--- grips')[0])      # the jointed hand, regions of its skin, frame(), seat(), save()
F4 = 'imrp'; rng = np.random.default_rng(3); MXV = np.array([-1., 1, 1]); rad = math.radians
fiA, onA, suA, palA = where(HP, HN, HW)
def take(m, n): i = np.nonzero(m)[0]; return i if len(i) <= n else np.sort(rng.choice(i, n, replace=False))
# every finger bone as a rigid patch of skin (palm side and flanks), and the palm
PH = {}
for i, f in enumerate(FN):
    for k in range(3): lo, hi = (k+.22 if k == 0 else k+.12), (k+.92 if k < 2 else k+1.05); PH[f+str(k+1)] = HP[take(onA & (fiA == i) & (suA > lo) & (suA < hi) & (palA > -.25), 130)]
pi = take((~onA) & (palA > .1) & (HP[:, 2] < -.004), 900); PALM, PW = HP[pi], HW[pi]

def distance(parts, lo, hi, h=.0012, mirror=False, seal=2):
    """signed distance to a weapon, sealed so the hand can never be 'inside' a hollow part, not even one that the box cuts open"""
    s = SDF.__new__(SDF); T = np.concatenate([np.fromfile(f'{GD}/{p}.f32', np.float32).reshape(-1, 3, 3).astype(float) for p in parts]); T = T*MXV if mirror else T; s.lo, s.h = np.array(lo, float), h; n = np.ceil((np.array(hi)-lo)/h).astype(int)+1; T = T[((T.max(1) > s.lo) & (T.min(1) < np.array(hi))).all(1)]; V = np.zeros(n, bool)
    for t, l in zip(T, np.max([np.linalg.norm(T[:, a]-T[:, b], axis=1) for a, b in ((1, 0), (2, 0), (2, 1))], 0)): k = max(2, int(l/(h*.7))+1); u, v = np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, k)); a = (u+v) <= 1.0001; u, v = u[a], v[a]; p = t[0]+u[:, None]*(t[1]-t[0])+v[:, None]*(t[2]-t[0]); i = np.round((p-s.lo)/h).astype(int); i = i[((i >= 0) & (i < n)).all(1)]; V[i[:, 0], i[:, 1], i[:, 2]] = True
    D = binary_dilation(V, iterations=seal) if seal else V.copy()
    for ax in range(3):
        for e in (0, -1): f = [slice(None)]*3; f[ax] = e; f = tuple(f); D[f] = binary_fill_holes(D[f])
    lab, k = label(~D); edge = np.unique(np.concatenate([np.take(lab, e, ax).ravel() for ax in range(3) for e in (0, -1)])); solid = ~np.isin(lab, edge[edge > 0])
    if seal: solid = distance_transform_edt(solid) > seal+.2
    solid |= V; s.D = gaussian_filter(((distance_transform_edt(~solid)-distance_transform_edt(solid))*h).astype(np.float32), .6); return s

# ---- the compiled part
NP = 96
def few(a, n): a = np.asarray(a); return a[np.linspace(0, len(a)-1, n).astype(int)] if len(a) >= n else np.concatenate([a, a[rng.integers(0, len(a), n-len(a))]])
FJ = np.array([[J[f+str(k)] for k in (1, 2, 3)] for f in F4]); FA = np.array([[FX[f+str(k)] for k in (1, 2, 3)] for f in F4]); FS = np.array([SP[f+'1'] for f in F4]); FP = np.array([[few(PH[f+str(k)], NP) for k in (1, 2, 3)] for f in F4]);
def palmat(th): q = np.zeros(NA); q[:5] = th; return pose(q, PALM, PW)                       # the palm's skin with the thumb already out of the way: its root is part of the palm
CAP = np.array([88., 105., 70.]); RAT = np.array([[.55, 1.2, .7], [.75, 1.15, .66], [1., 1.1, .62], [1.3, 1., .58], [1.7, .9, .55]])      # furthest a joint bends; how the three share a curl
@njit(fastmath=True, cache=True)
def sd1(D, lo, ih, x, y, z):
    a = (x-lo[0])*ih; b = (y-lo[1])*ih; c = (z-lo[2])*ih; n0, n1, n2 = D.shape
    if a < 0: a = 0.
    if b < 0: b = 0.
    if c < 0: c = 0.
    if a > n0-1.001: a = n0-1.001
    if b > n1-1.001: b = n1-1.001
    if c > n2-1.001: c = n2-1.001
    i = int(a); j = int(b); k = int(c); a -= i; b -= j; c -= k
    return ((D[i, j, k]*(1-c)+D[i, j, k+1]*c)*(1-b)+(D[i, j+1, k]*(1-c)+D[i, j+1, k+1]*c)*b)*(1-a)+((D[i+1, j, k]*(1-c)+D[i+1, j, k+1]*c)*(1-b)+(D[i+1, j+1, k]*(1-c)+D[i+1, j+1, k+1]*c)*b)*a
@njit(fastmath=True, cache=True)
def rot(ax, deg):
    t = deg*math.pi/180; s = math.sin(t); c = 1-math.cos(t); x, y, z = ax[0], ax[1], ax[2]; R = np.empty((3, 3)); R[0, 0] = 1-c*(y*y+z*z); R[0, 1] = -s*z+c*x*y; R[0, 2] = s*y+c*x*z; R[1, 0] = s*z+c*x*y; R[1, 1] = 1-c*(x*x+z*z); R[1, 2] = -s*x+c*y*z; R[2, 0] = -s*y+c*x*z; R[2, 1] = s*x+c*y*z; R[2, 2] = 1-c*(x*x+y*y); return R
@njit(fastmath=True, cache=True)
def mm(A, B):
    C = np.empty((3, 3))
    for i in range(3):
        for j in range(3): C[i, j] = A[i, 0]*B[0, j]+A[i, 1]*B[1, j]+A[i, 2]*B[2, j]
    return C
@njit(fastmath=True, cache=True)
def mv(A, v): return np.array([A[0, 0]*v[0]+A[0, 1]*v[1]+A[0, 2]*v[2], A[1, 0]*v[0]+A[1, 1]*v[1]+A[1, 2]*v[2], A[2, 0]*v[0]+A[2, 1]*v[1]+A[2, 2]*v[2]])
@njit(fastmath=True, cache=True)
def third(D, lo, ih, P, M, T):
    """third smallest distance of a set of points: near enough the closest, but deaf to one stray point"""
    a = b = c = 9.
    for i in range(P.shape[0]):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; d = sd1(D, lo, ih, M[0, 0]*x+M[0, 1]*y+M[0, 2]*z+T[0], M[1, 0]*x+M[1, 1]*y+M[1, 2]*z+T[1], M[2, 0]*x+M[2, 1]*y+M[2, 2]*z+T[2])
        if d < a: c = b; b = a; a = d
        elif d < b: c = b; b = d
        elif d < c: c = d
    return c
@njit(fastmath=True, cache=True)
def fgaps(D, lo, ih, R, t, f, sp, ang, k0, FJ, FA, FS, FP, g):
    R1 = mm(rot(FS[f], sp), rot(FA[f, 0], ang[0])); T1 = FJ[f, 0]-mv(R1, FJ[f, 0]); R2 = mm(R1, rot(FA[f, 1], ang[1])); T2 = mv(R1, FJ[f, 1])+T1-mv(R2, FJ[f, 1]); R3 = mm(R2, rot(FA[f, 2], ang[2])); T3 = mv(R2, FJ[f, 2])+T2-mv(R3, FJ[f, 2])
    if k0 < 1: g[0] = third(D, lo, ih, FP[f, 0], mm(R, R1), mv(R, T1)+t)
    if k0 < 2: g[1] = third(D, lo, ih, FP[f, 1], mm(R, R2), mv(R, T2)+t)
    g[2] = third(D, lo, ih, FP[f, 2], mm(R, R3), mv(R, T3)+t)
@njit(fastmath=True, cache=True)
def fclose(D, lo, ih, R, t, f, sp, r, eps, FJ, FA, FS, FP, CAP, start):
    """curl one finger; when a bone lands, it and those before it stop, the rest go on"""
    ang = np.array([start*r[0], start*r[1], start*r[2]]); g = np.zeros(3); free = 0; st = 5.
    while free < 3:
        fgaps(D, lo, ih, R, t, f, sp, ang, free, FJ, FA, FS, FP, g); hit = -1
        for k in range(free, 3):
            if g[k] < -eps: hit = k; break
        if hit >= 0: free = hit+1; continue
        cur = ang.copy(); a = 0.; done = False
        while True:
            a += st; tr = cur.copy(); cap = True
            for k in range(free, 3): tr[k] = min(cur[k]+a*r[k], CAP[k]); cap = cap and tr[k] >= CAP[k]-1e-9
            fgaps(D, lo, ih, R, t, f, sp, tr, free, FJ, FA, FS, FP, g); hit = -1
            for k in range(free, 3):
                if g[k] < -eps: hit = k; break
            if hit >= 0:
                l = a-st; h = a
                for _ in range(4):
                    m = .5*(l+h); q = cur.copy()
                    for k in range(free, 3): q[k] = min(cur[k]+m*r[k], CAP[k])
                    fgaps(D, lo, ih, R, t, f, sp, q, free, FJ, FA, FS, FP, g); any_ = -1
                    for k in range(free, 3):
                        if g[k] < -eps: any_ = k; break
                    if any_ >= 0: h = m; hit = any_
                    else: l = m
                for k in range(free, 3): ang[k] = min(cur[k]+l*r[k], CAP[k])
                free = hit+1; break
            if cap: ang = tr; done = True; break
        if done: break
    fgaps(D, lo, ih, R, t, f, sp, ang, 0, FJ, FA, FS, FP, g); return ang, g
@njit(fastmath=True, cache=True)
def fbest(D, lo, ih, R, t, f, sp, want, sg, eps, FJ, FA, FS, FP, CAP, RAT, start):
    bc = 1e9; ba = np.zeros(3); bg = np.zeros(3); w = (.5, .8, 1.1)
    for i in range(RAT.shape[0]):
        a, g = fclose(D, lo, ih, R, t, f, sp, RAT[i], eps, FJ, FA, FS, FP, CAP, start); c = 0.
        for k in range(3): c += w[k]*min(max(g[k]*1000, 0.), 20.)*.32+.9*max(0., -g[k]*1000-1.8)+((a[k]-want[k])/sg[k])**2*.55
        c += .02*abs(a[2]-.6*a[1])
        if c < bc: bc = c; ba = a; bg = g
    return bc, ba, bg
@njit(fastmath=True, cache=True)
def cost(D, lo, ih, R, t, spr, R0, t0, want, sg, use, eps, wt, aimp, aimt, aimw, fore, FJ, FA, FS, FP, PLM, CAP, RAT, start, A, G):
    """palm sunk in, palm hollow, fingers off the surface or bent unlike a hand's, far from the pose asked for, wrist bent"""
    n = PLM.shape[0]; d = np.empty(n); pen = 0.; mx = 0.
    for i in range(n):
        x, y, z = PLM[i, 0], PLM[i, 1], PLM[i, 2]; v = 1000*sd1(D, lo, ih, R[0, 0]*x+R[0, 1]*y+R[0, 2]*z+t[0], R[1, 0]*x+R[1, 1]*y+R[1, 2]*z+t[1], R[2, 0]*x+R[2, 1]*y+R[2, 2]*z+t[2]); d[i] = v; q = -v-wt[7]
        if q > 0: pen += q; mx = max(mx, q)
    d = np.sort(d); c = wt[0]*pen/n*8+.45*mx; m = int(n*wt[1]); s = 0.
    for i in range(m): s += min(max(d[i], 0.), 14.)
    c += wt[2]*s/max(m, 1)
    if c > 60: return c
    for f in range(4):
        if not use[f]: continue
        cc, a, g = fbest(D, lo, ih, R, t, f, spr[f], want[f], sg, eps, FJ, FA, FS, FP, CAP, RAT, start); c += cc; A[f] = a; G[f] = g
    for f in range(3):
        if use[f] and use[f+1]: c += .010*abs(A[f, 0]-A[f+1, 0])+.010*abs(A[f, 1]-A[f+1, 1])
    tr = 0.
    for i in range(3):
        for j in range(3): tr += R0[i, j]*R[i, j]
    ang = math.acos(min(1., max(-1., (tr-1)/2)))*180/math.pi; c += wt[3]*max(0., ang-wt[4])**1.3*.1; dd = 1000*math.sqrt((t[0]-t0[0])**2+(t[1]-t0[1])**2+(t[2]-t0[2])**2); c += wt[5]*max(0., dd-wt[6])*.1
    for i in range(aimp.shape[0]): v = mv(R, aimp[i])+t-aimt[i]; c += aimw[i]*1000*math.sqrt(v[0]**2+v[1]**2+v[2]**2)*.1
    if fore[3] > 0: z = R[0, 2]*fore[0]+R[1, 2]*fore[1]+R[2, 2]*fore[2]; b = math.acos(min(1., max(-1., z)))*180/math.pi; c += fore[3]*max(0., b-22)*.1
    return c
@njit(cache=True)
def unit(): v = np.random.normal(0, 1, 3); return v/math.sqrt(v[0]**2+v[1]**2+v[2]**2)
@njit(fastmath=True, cache=True)
def run(D, lo, ih, R0, t0, spr0, RW, tW, sW, want, sg, use, eps, wt, aimp, aimt, aimw, fore, FJ, FA, FS, FP, PLM, CAP, RAT, start, n, sr, st, ss_, seed, starts):
    """starts-1 searches from the first guess and near it, one from the hold there is already"""
    np.random.seed(seed); A = np.zeros((4, 3)); G = np.zeros((4, 3)); BR = R0.copy(); Bt = t0.copy(); Bs = spr0.copy(); bA = A.copy(); bG = G.copy(); BC = 1e9; first = 0.
    for rs in range(starts):
        R = R0.copy(); t = t0.copy(); s = spr0.copy()
        if rs == starts-1: R = RW.copy(); t = tW.copy(); s = sW.copy()
        elif rs: R = mm(R, rot(unit(), np.random.normal(0, sr[0]))); t = t+np.random.normal(0, 1, 3)*st[0]*.001
        c = cost(D, lo, ih, R, t, s, R0, t0, want, sg, use, eps, wt, aimp, aimt, aimw, fore, FJ, FA, FS, FP, PLM, CAP, RAT, start, A, G)
        if rs == 0: first = c
        a_ = A.copy(); g_ = G.copy()
        for i in range(n):
            u = i/n; q = (1-u); sa = sr[1]+(sr[0]-sr[1])*q*q; sb = st[1]+(st[0]-st[1])*q*q
            Rn = mm(R, rot(unit(), np.random.normal(0, sa))); tn = t+np.random.normal(0, 1, 3)*sb*.001; sn = s+np.random.normal(0, 1, 4)*ss_*(.3+q)
            for f in range(4): sn[f] = min(max(sn[f], spr0[f]-7), spr0[f]+7)
            v = cost(D, lo, ih, Rn, tn, sn, R0, t0, want, sg, use, eps, wt, aimp, aimt, aimw, fore, FJ, FA, FS, FP, PLM, CAP, RAT, start, A, G); sv = 0.
            for f in range(4): sv += abs(sn[f]-spr0[f])*.015
            v += sv
            if v < c: c = v; R = Rn; t = tn; s = sn; a_ = A.copy(); g_ = G.copy()
        if c < BC: BC = c; BR = R; Bt = t; Bs = s; bA = a_; bG = g_
    return first, BC, BR, Bt, Bs, bA, bG

# ---- what the holds are written in
def settle(sdf, R, t, want, sg=(16, 18, 14), spr=(4, 1, -2, -6), use='imrp', eps=.0012, aims=(), fore=None, palm=(1., .28, 1.), turn=(1., 6.), shift=(1., 6.), n=1500, sr=(9, 1.), st=(9, .8), ss_=1.2, seed=1, starts=3, start=0., name='', thumb0=(30, -15, 12, 10, 8), soft=1.4):
    """want: the bends each finger should roughly have. palm: cost of sinking in, share of it that must touch, cost of not touching. turn, shift: (cost, free degrees / mm) of leaving the first guess"""
    PLM = few(palmat(thumb0), 520).copy(); ap = np.array([a[0] for a in aims], float).reshape(-1, 3); at = np.array([a[1] for a in aims], float).reshape(-1, 3); aw = np.array([a[2] for a in aims], float); fo = np.zeros(4)
    if fore is not None: v = np.array(fore[:3], float); fo[:3] = v/np.linalg.norm(v); fo[3] = fore[3]
    was = out.get({'m7 right': 'm7_trig', 'p right': 'p_trig'}.get(name, name)); w0 = (np.array(was['R'], float), np.array(was['t'], float), np.clip(np.array(was['q'], float)[5::4], np.array(spr)-7., np.array(spr)+7.)) if was else (np.array(R, float), np.array(t, float), np.array(spr, float))
    f0, c, Rb, tb, s, A, G = run(sdf.D.astype(np.float64), np.array(sdf.lo, float), 1/float(sdf.h), np.array(R, float), np.array(t, float), np.array(spr, float), *w0, np.array(want, float), np.array(sg, float), np.array([f in use for f in F4]), eps, np.array([*palm, *turn, *shift, soft], float), ap, at, aw, fo, FJ, FA, FS, FP, PLM, CAP, RAT, float(start), int(n), np.array(sr, float), np.array(st, float), float(ss_), seed, starts)
    q = np.zeros(NA); q[:5] = thumb0
    for i in range(4): q[5+4*i] = s[i]; q[6+4*i:9+4*i] = A[i]
    d = sdf(palmat(thumb0)@Rb.T+tb)*1000; print(f'{name:8s} cost {f0:.1f} -> {c:.2f}  turned {math.degrees(Ro.from_matrix(np.array(R).T@Rb).magnitude()):.0f} deg moved {np.linalg.norm(tb-t)*1000:.0f} mm  palm deepest {d.min():.1f}, within 3 mm {(d < 3).mean()*100:.0f}%', ' '.join(f'{f}:{np.round(A[i]).astype(int).tolist()}/{np.round(G[i]*1000, 1).tolist()}' for i, f in enumerate(F4) if f in use), flush=True); return Rb, tb, q
def lay(sdf, R, t, eps=.0015, span=.05):
    """slide the hand along its palm's normal until the palm rests on the surface"""
    n = -R[:, 1]; s = np.linspace(-span, span, 81); D = np.array([np.partition(sdf(PALM@R.T+t+n*v), 6)[6] for v in s])
    if not (D > -eps).any(): return t
    bad = np.nonzero(D <= -eps)[0]; return t+n*s[max(bad[0]-1 if len(bad) else len(s)-1, 0)]
def bend(fn, starts, lo, hi, it):
    b = None
    for s0 in starts:
        r = least_squares(fn, np.clip(s0, lo, hi), bounds=(lo-.5, hi+.5), method='trf', diff_step=3e-3, max_nfev=it, loss='soft_l1', f_scale=5.)
        if b is None or r.cost < b.cost: b = r
    return b.x
def thumb(sdf, R, t, q, tip, at2=None, w=1., skin=.0010, prior=(20, -10, 10, 14, 16), kp=.02):
    """bend the thumb so that its pad rests at `tip` (weapon space) without sinking in"""
    q = np.array(q, float); pr = np.array(prior, float); tip = np.array(tip, float); L = np.maximum(LO[:5], [-32, -48, -12, 0, 0]); H = np.minimum(HI[:5], [48, 45, 30, 60, 60]); pad = reg['t3']; i2 = reg['t2']; al = np.nonzero(hw[:, IX['t1']:IX['t3']+1].sum(1) > .35)[0]
    def f(v):
        a = q.copy(); a[:5] = v; X = pose(a)@R.T+t; d = sdf(X[al]); e = [np.minimum(d+skin, 0)*1000*1.4, (X[pad].mean(0)-tip)*1000*w, (v-pr)*kp, np.r_[np.minimum(v-L, 0), np.maximum(v-H, 0)]*.8, [np.clip(np.sort(sdf(X[pad])*1000)[:12].mean(), -3, 15)*.9]]
        if at2 is not None: e.append((X[i2].mean(0)-np.array(at2))*1000*w*.6)
        return np.concatenate([np.ravel(x) for x in e])
    a = q.copy(); a[:5] = bend(f, [pr+np.array(o) for o in ((0, 0, 0, 0, 0), (10, 10, -5, 5, 5), (-6, -15, 10, 10, 10), (5, -25, 15, 0, 0), (8, 20, -10, 8, 8))], L+.5, H-.5, 60); X = pose(a)@R.T+t; print('  thumb', np.round(a[:5]).astype(int).tolist(), 'gap', round(float(np.sort(sdf(X[pad]))[:12].mean()*1000), 1), 'deepest', round(float(sdf(X[al]).min()*1000), 1)); return a
def finger(sdf, R, t, q, f, tip, w=1., prior=None, kp=.05, skin=.0009, name='', lo=(-16, -8, -2, -2), hi=(24, 95, 108, 75)):
    """bend one finger so its pad rests at `tip` (weapon space); the rest of the hand stays"""
    i = F4.index(f); q = np.array(q, float); sl = slice(5+4*i, 9+4*i); pr = np.array(prior, float); tip = np.array(tip, float); pad = reg[f+'3']; al = np.nonzero(hw[:, IX[f+'1']:IX[f+'3']+1].sum(1) > .35)[0]; L, H = np.array(lo, float), np.array(hi, float)
    def fn(v): a = q.copy(); a[sl] = v; X = pose(a)@R.T+t; d = sdf(X[al]); return np.concatenate([np.ravel(x) for x in (np.minimum(d+skin, 0)*1000*1.4, (X[pad].mean(0)-tip)*1000*w, (v-pr)*kp, np.r_[np.minimum(v-L, 0), np.maximum(v-H, 0)]*.8, [(v[3]-.62*v[2])*.05])])
    a = q.copy(); a[sl] = bend(fn, [pr+np.array(o) for o in ((0, 0, 0, 0), (0, 12, -8, 0), (4, -10, 12, 6), (-4, 20, 20, 10), (14, -12, -20, -12), (18, -22, -30, -18), (10, 0, -34, -20))], L+.3, H-.3, 80); X = pose(a)@R.T+t; print(f'  {name} {np.round(a[sl]).astype(int).tolist()} pad {np.linalg.norm(X[pad].mean(0)-tip)*1000:.1f} mm from where it should be, deepest {sdf(X[al]).min()*1000:.1f}'); return a

#--- holds
out = json.load(open(OUT)) if os.path.exists(OUT) else {}; want = sys.argv[4:]; go = lambda n: not want or n in want
def keep(n, R, t, q, left=False): out[n] = dict(R=np.round(R, 5).tolist(), t=np.round(t, 5).tolist(), q=np.round(q, 2).tolist(), left=left); save(out, OUT)
def facing(f, b): f = np.array(f, float); f /= np.linalg.norm(f); b = np.array(b, float); b -= f*b.dot(f); b /= np.linalg.norm(b); return frame(f, b)                       # where the fingers point, where the back of the hand looks
def left(f, b, at, s): R = facing(np.array(f)*MXV, np.array(b)*MXV); return R, lay(s, R, seat(R, 'mid', np.array(at)*MXV))
def cast(h, name):
    """the hand as it holds, wrist closed, as one more thing for the other hand to close on"""
    W = g['W'].astype(float).copy(); W[:, 3] += W[:, :3].sum(1); W[:, :3] = 0; X = pose(np.array(h['q']), g['P'].astype(float), W)@np.array(h['R']).T+np.array(h['t']); T = X.reshape(-1, 3, 3); K = np.round(T*1e5).astype(np.int64); c = Counter(); e = {}
    for i in range(len(T)):
        for a, b in ((0, 1), (1, 2), (2, 0)): u, v = tuple(K[i, a]), tuple(K[i, b]); k = (u, v) if u < v else (v, u); c[k] += 1; e[k] = (T[i, a], T[i, b])
    rim = [e[k] for k, n in c.items() if n == 1]; m = np.array(rim).reshape(-1, 3).mean(0); np.concatenate([X]+[np.array([a, b, m]) for a, b in rim]).astype(np.float32).tofile(f'{GD}/{name}.f32')
WEB = np.array([-.045, -.036, -.070])                                       # the skin between thumb and forefinger, that goes high on a pistol grip
MCP = J['i1']
al_ = np.nonzero(hw[:, IX['i1']:IX['i3']+1].sum(1) > .35)[0]; FI, FIW, PADI = hp[al_], hw[al_], np.isin(al_, reg['i3'])      # all the skin of the forefinger, and its pad
def point(s, R, t, q, goal, rng, wn=1., name=''):
    """the forefinger with its pad at goal, found by trying every bend, then ever smaller steps round the best (a search downhill gets stuck on the trigger guard)"""
    def cost(v): a = q.copy(); a[5:9] = v; X = pose(a, FI, FIW)@R.T+t; d = s(X)*1000; return float((np.minimum(d+.9, 0)**2).sum())*.05+np.linalg.norm((X[PADI].mean(0)-goal)*1000)*wn+.03*abs(v[3]-.6*v[2]), d.min()
    G = [np.linspace(a, b, n) for a, b, n in rng]
    for _ in range(5): L = [(cost((a, b, c, d))[0], (a, b, c, d)) for a in G[0] for b in G[1] for c in G[2] for d in G[3]]; v = min(L, key=lambda x: x[0])[1]; G = [np.clip(np.linspace(x-(g[1]-g[0])*.6, x+(g[1]-g[0])*.6, 5), r[0], r[1]) for x, g, r in zip(v, G, rng)]
    c, d = cost(v); print('  ', name, np.round(v, 1), 'cost', round(c, 1), 'deepest %.1f mm' % d, flush=True); a = q.copy(); a[5:9] = v; return a
def firing(k, parts, box, al, fy, mcp, web, wants, th, tip, at2, safe, trig, back, soft=4.):
    """the trigger hand: its back behind the grip, web high, first knuckle where the photographs have it, three fingers round the grip, thumb along the side; the forefinger straight along the frame, on the trigger, and pulling"""
    s = distance(parts, *box); f = np.array((-math.sin(al), fy, -math.cos(al))); R = facing(f/np.linalg.norm(f), (math.cos(al), 0, -math.sin(al))); t = np.array(mcp)-R@MCP
    R, t, q = settle(s, R, t, want=wants, use='mrp', name=k+' right', turn=(5., 2), shift=(1.2, 4), n=2200, starts=6, aims=[(WEB, np.array(web), 6.), (MCP, np.array(mcp), 6.)], palm=(1.2, .60, 1.6), thumb0=th, soft=soft); q = thumb(s, R, t, q, tip, at2=at2, prior=(*th[:3], 22, 12) if k == 'm7' else th, kp=.09)
    keep(k+'_safe', R, t, point(s, R, t, q, np.array(safe), [(-5, 32, 6), (-20, 20, 7), (0, 16, 3), (0, 10, 2)], name='straight')); a = point(s, R, t, q, np.array(trig), [(-8, 28, 6), (-16, 60, 8), (0, 90, 7), (0, 60, 5)], 1.4, 'on the trigger'); keep(k+'_trig', R, t, a)
    v = a[5:9]; keep(k+'_pull', R, t, point(s, R, t, q, np.array(trig)+back, [(max(v[0]-6, -8), min(v[0]+6, 30), 3), (v[1]-4, v[1]+14, 5), (v[2]-4, v[2]+20, 6), (v[3]-4, v[3]+16, 5)], 1.4, 'pulling'))
G7 = ['spear_main', 'spear_mag', 'spear_sel', 'spear_boltrel', 'spear_magrel']; P5 = ['pistol_main', 'pistol_slide', 'pistol_catch', 'pistol_safety', 'pistol_mag']; WELL = ['spear_main', 'spear_mag', 'spear_boltrel', 'spear_magrel', 'spear_side', 'spear_trig']
if go('m7'): firing('m7', G7, ((-.10, -.20, -.01), (.12, .08, .26)), rad(-14), .02, (.034, -.031, .110), (-.001, -.022, .152), [(20, 20, 10), (50, 80, 46), (52, 82, 46), (52, 80, 44)], (46, -34, 16, 20, 10), (-.0155, -.018, .082), (-.022, -.020, .106), (.0100, -.0085, .0490), (-.0020, -.0285, .0672), (0, .0006, .0062))
if go('m7_fore'):                                                          # the whole left hand closed round the rifle's front grip, under the barrel: palm on its left, four fingers round the far side, and the thumb forward along the handguard, in one line with the forearm. The hand points 36 degrees to the right and 26 up, so that the wrist is straight for an elbow that hangs at the ribs: hands.js straight() does the rest
    s = distance(['spear_main', 'spear_side', 'm7_fg'], (-.15, -.20, -.42), (.17, .17, -.02), mirror=True); at = lambda *v: np.array(v)*MXV; yw, up, r, ov = rad(36), rad(26), .0325, .022; f = np.array((math.sin(yw)*math.cos(up), math.sin(up), -math.cos(yw)*math.cos(up))); b = np.array((-math.cos(yw), 0, -math.sin(yw))); b -= f*(b@f); b /= np.linalg.norm(b); R = facing(f*MXV, b*MXV)
    mc = at(-.0038-math.cos(yw)*r+f[0]*ov/math.cos(up), -.0262, -.247-math.sin(yw)*r+f[2]*ov/math.cos(up)); t = mc-R@J['m1']; d = np.array((-.30, -.32, .90)); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=[(56, 74, 42), (58, 76, 44), (58, 76, 44), (56, 72, 42)], sg=(9, 11, 8), spr=(3, 1, -1, -3), ss_=0., name='m7_fore', turn=(3., 6), shift=(6., 6), n=1600, starts=4, palm=(1.6, .42, 1.8), sr=(7, .8), st=(7, .7), fore=[*(d*MXV), .5], aims=[(J['m1'], mc, 6.)], thumb0=(-20, -20, 20, 2, 2), soft=2.)
    keep('m7_fore', R, t, thumb(s, R, t, q, at(-.0262, .046, -.290), prior=(-22, -18, 18, 2, 4), kp=.06), True)
if go('k_fore'):                                                           # the camcorder's handle, which has the shape of that grip: the same fist, but with the camera on top of it the thumb closes round the side you see
    s = distance(['spear_main', 'spear_side', 'm7_fg'], (-.15, -.20, -.42), (.17, .17, -.02), mirror=True); at = lambda *v: np.array(v)*MXV; f = np.array((.559, .309, -.769)); f /= np.linalg.norm(f); b = np.array((-.809, 0, -.588)); b -= f*(b@f); b /= np.linalg.norm(b); R = facing(f*MXV, b*MXV); mc = at(-.0232, -.0332, -.2883); t = mc-R@J['m1']; d = np.array((-.30, -.32, .90)); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=[(56, 74, 42), (58, 76, 44), (58, 76, 44), (56, 72, 42)], sg=(9, 11, 8), spr=(3, 1, -1, -3), ss_=0., name='k_fore', turn=(3., 6), shift=(6., 6), n=1600, starts=4, palm=(1.6, .42, 1.8), sr=(7, .8), st=(7, .7), fore=[*(d*MXV), .5], aims=[(J['m1'], mc, 6.)], thumb0=(34, -18, 10, 14, 14), soft=2.)
    ring = lambda deg, y, r: at(-.0038+math.sin(rad(deg))*r, y, -.2425-(-y-.02)*.17+math.cos(rad(deg))*r)                                # a place round the post: degrees to the right of the side that faces you
    keep('k_fore', R, t, thumb(s, R, t, q, ring(58, -.023, .024), at2=ring(-4, -.020, .024), prior=(36, -14, 24, 40, 44), kp=.10), True)
if go('m7_mag'):
    s = distance(WELL, (-.12, -.24, -.14), (.14, .10, .20), mirror=True); R, t = left((.06, .26, -.96), (-1, -.10, 0), (-.0177, -.090, .006), s)
    R, t, q = settle(s, R, t, want=[(44, 62, 38), (46, 64, 38), (46, 64, 38), (46, 60, 36)], name='m7_mag', turn=(2.4, 3), shift=(1., 8), n=1700, starts=5, palm=(1., .40, 1.4), thumb0=(30, -15, 10, 16, 12)); keep('m7_mag', R, t, thumb(s, R, t, q, np.array((-.024, -.078, .040))*MXV, prior=(30, -15, 14, 20, 14), kp=.05), True)
if go('m7_bolt'):                                                          # still round the magazine, the thumb up on the bolt release
    s = distance(WELL, (-.12, -.24, -.14), (.14, .10, .20), mirror=True); R, t = left((.05, .40, -.92), (-1, -.05, 0), (-.0215, -.050, .012), s)
    R, t, q = settle(s, R, t, want=[(34, 46, 28), (38, 50, 30), (40, 52, 32), (42, 52, 32)], name='m7_bolt', turn=(2.0, 4), shift=(1., 10), n=1700, starts=5, palm=(1., .35, 1.1), thumb0=(10, -10, -4, 10, 8)); keep('m7_bolt', R, t, thumb(s, R, t, q, np.array((-.0240, .0125, .045))*MXV, w=1.4, prior=(8, -10, -2, 12, 10), kp=.03), True)
if go('p'): firing('p', P5, ((-.10, -.21, -.11), (.13, .06, .17)), rad(-25), .06, (.032, -.036, .050), (.002, -.028, .098), [(20, 20, 10), (50, 78, 44), (52, 80, 44), (52, 78, 42)], (46, -36, 16, 20, 10), (-.0215, -.024, .028), (-.0250, -.030, .052), (.0190, -.0185, -.016), (.0005, -.0385, -.0035), (0, .0004, .0060))
if go('p_sup'):                                                            # the support hand closes over the firing hand's fingers, its thumb forward along the frame and the other one resting on it
    cast(out['p_trig'], 'rh_pistol'); s = distance(P5+['rh_pistol'], (-.12, -.24, -.14), (.17, .06, .31), h=.0015, mirror=True); d = np.array((-.38, -.45, .81)); d /= np.linalg.norm(d); f = np.array((.12, -.24, -.92)); R, t = left(f/np.linalg.norm(f), (-.98, .05, -.12), (-.050, -.094, .034), s)
    R, t, q = settle(s, R, t, want=[(56, 74, 40), (58, 76, 42), (58, 74, 42), (56, 70, 40)], name='p_sup', turn=(3.2, 4), shift=(.8, 14), n=1700, starts=5, palm=(2.6, .30, 1.5), fore=[*(d*MXV), .7], aims=[(MCP, np.array((-.036, -.070, .008))*MXV, 3.0)], thumb0=(10, -30, 20, 4, 2), soft=1.2); keep('p_sup', R, t, thumb(s, R, t, q, np.array((-.0215, -.0225, -.016))*MXV, at2=np.array((-.026, -.030, .012))*MXV, prior=(10, -34, 26, 6, 6), kp=.05), True)
if go('p_mag'):
    s = distance(['pistol_mag'], (-.14, -.26, -.14), (.15, .05, .24), mirror=True); R, t = left((.10, .34, -.94), (-1, -.10, 0), (-.0160, -.118, .078), s)
    R, t, q = settle(s, R, t, want=[(48, 66, 40), (52, 72, 42), (54, 74, 42), (54, 72, 40)], name='p_mag', turn=(2.4, 3), shift=(1.2, 6), n=1700, starts=5, palm=(1., .25, 1.2), thumb0=(34, -15, 10, 16, 12)); keep('p_mag', R, t, thumb(s, R, t, q, np.array((-.014, -.085, .100))*MXV, prior=(34, -15, 14, 20, 14), kp=.05), True)
if go('p_push'):                                                           # the heel of the hand sends the magazine home
    cast(out['p_safe'], 'rh_pistol'); s = distance(P5+['rh_pistol'], (-.15, -.27, -.14), (.17, .06, .31), h=.0015, mirror=True); R, t = left((.30, .22, -.93), (-.30, -.95, -.12), (-.004, -.142, .074), s)
    R, t, q = settle(s, R, t, want=[(44, 46, 28), (46, 50, 30), (46, 50, 30), (44, 48, 28)], name='p_push', turn=(2.6, 3), shift=(1.5, 8), n=1500, starts=4, palm=(1., .20, 1.2), thumb0=(20, -15, 4, 8, 8)); q[:5] = [14, -14, 8, 10, 10]; keep('p_push', R, t, q, True)
if go('a_fore'):                                                          # a fist on the launcher's front grip, the forearm coming from below and behind
    s = distance(['at4_main', 'at4_fg'], (-.14, -.18, -.40), (.17, .12, -.18), mirror=True); al = rad(-15); R, t = left((math.sin(al)*.97, .20, -math.cos(al)*.97), (-math.cos(al), 0, -math.sin(al)), (-.013, -.087, -.288), s); d = np.array((-.25, -.55, .80)); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=[(60, 86, 46), (64, 88, 46), (64, 86, 46), (62, 80, 44)], name='a_fore', turn=(2.2, 3), shift=(.8, 10), n=1700, starts=5, palm=(1., .45, 1.5), fore=[*(d*MXV), .8], thumb0=(42, -22, 12, 20, 20), soft=3.5); keep('a_fore', R, t, thumb(s, R, t, q, np.array((.0177, -.074, -.310))*MXV, prior=(40, -22, 14, 32, 34), kp=.06), True)
# the knob of a bolt handle, worked by a hand that stays low: the forearm comes up from the lower right, the palm looks up and back, two fingers hook round the front of the knob from below and the thumb lies behind it.
# s_bolt is how it is taken when the handle is down, s_lift when it is up. s_lift is solved with the handle turned up, and written down as if the hand were part of the bolt (view.js turns it with the handle)
KNOB, BORE, UP = np.array((.0715, -.0015, .1300)), np.array((0, .036, 0)), rad(62)
def about(X, a): c, s_ = math.cos(a), math.sin(a); return (np.asarray(X)-BORE)@np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]).T+BORE
def onknob(name, a, f, b, off, d, want, tip, prior, **o):
    np.concatenate([about(np.fromfile(f'{GD}/mk22_bolt.f32', np.float32).reshape(-1, 3), a)]).astype(np.float32).tofile(f'{GD}/_bolt.f32'); s = distance(['_bolt', 'mk22_main', 'mk22_scope'], (-.06, -.17, -.04), (.26, .22, .36)); k = about(KNOB, a); R = facing(np.array(f)/np.linalg.norm(f), b); t = lay(s, R, seat(R, 'pads', k+np.array(off))); d = np.array(d, float); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=want, name=name, turn=o.get('turn', (3.0, 5)), shift=o.get('shift', (1.6, 9)), n=2200, starts=6, palm=(.8, .25, 1.0), fore=[*d, .9], thumb0=(26, -18, 8, 18, 14), soft=1.6, spr=(3, 1, -1, -3)); q = thumb(s, R, t, q, k+np.array(tip), prior=prior, kp=.05)
    c, s_ = math.cos(-a), math.sin(-a); Z = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]); keep(name, Z@R, about(t, -a), q); return R, t, q
if go('s_bolt'): onknob('s_bolt', 0, (-.44, .46, -.77), (.12, -.86, -.50), (.002, -.014, .000), (.44, -.52, .73), [(44, 60, 36), (48, 64, 38), (52, 66, 38), (56, 66, 38)], (.006, .006, .015), (26, -18, 12, 22, 18))
if go('s_lift'): onknob('s_lift', UP, (-.40, .56, -.72), (.40, -.62, -.67), (.006, -.012, .002), (.42, -.62, .66), [(44, 62, 36), (48, 66, 38), (54, 68, 38), (58, 68, 38)], (.004, .008, .015), (26, -18, 12, 22, 18))
def tube(name, ax, a, b, l=.30, n=48):
    """a pipe through the origin along axis ax, a by b thick"""
    o = [i for i in range(3) if i != ax]; T = []; P = lambda k, e: (lambda v: (v.__setitem__(o[0], a*math.cos(k)), v.__setitem__(o[1], b*math.sin(k)), v.__setitem__(ax, e), v)[3])(np.zeros(3))
    for i in range(n): k, m = 2*math.pi*i/n, 2*math.pi*(i+1)/n; T += [[P(k, -l), P(m, -l), P(m, l)], [P(k, -l), P(m, l), P(k, l)], [P(k, -l), P(m, -l), [0, 0, 0]], [P(k, l), P(m, l), [0, 0, 0]]]
    np.array(T, np.float32).reshape(-1, 3).tofile(f'{GD}/{name}.f32')
# Climbing, for the right hand: x to the right along the wall, y up, z towards the climber, the bar through the origin. The world is seen through a wider lens than the hands, so
# there a pipe looks a fifth thinner than it is: that is the one the fingers close on. Along the pipe the hand lies aslant, as on a rope, because the forearm comes from below.
if go('c_pole'):
    tube('c_pole', 1, .0245, .029); s = distance(['c_pole'], (-.14, -.16, -.14), (.16, .16, .14)); el, tn = rad(40), rad(30); f = np.array((-math.sin(tn)*math.cos(el), math.sin(el), -math.cos(tn)*math.cos(el))); b = np.cross(f, (0, 1, 0)); b /= np.linalg.norm(b); R = facing(f, b); mc = b*.0425+f*.018; t = mc-R@J['m1']; d = np.array((.36, -.80, .48)); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=[(42, 60, 36), (46, 64, 38), (50, 64, 38), (52, 60, 36)], sg=(12, 12, 9), spr=(4, 1, -1, -4), name='c_pole', turn=(3., 5), shift=(3., 6), n=1700, starts=5, palm=(1.4, .42, 1.8), sr=(7, .8), st=(7, .7), fore=[*d, .3], aims=[(J['m1'], mc, 2.)], thumb0=(26, -18, 8, 14, 12), soft=1.8); keep('c_pole', R, t, thumb(s, R, t, q, np.array((-.026, .040, .018)), at2=np.array((.000, .034, .029)), prior=(28, -14, 12, 26, 24), kp=.06))
if go('c_rung'):
    tube('c_rung', 0, .0122, .0145); s = distance(['c_rung'], (-.16, -.14, -.14), (.16, .16, .14), h=.001); f = np.array((-.06, .72, -.69)); f /= np.linalg.norm(f); b = np.cross((1, 0, 0), f); b /= np.linalg.norm(b); b = b if b[2] > 0 else -b; R = facing(f, b); mc = b*.0305+f*.014; t = mc-R@J['m1']; d = np.array((.10, -.80, .58)); d /= np.linalg.norm(d)
    R, t, q = settle(s, R, t, want=[(58, 80, 48), (60, 84, 50), (60, 84, 50), (58, 80, 46)], sg=(12, 12, 9), spr=(3, 1, -1, -3), name='c_rung', turn=(3., 6), shift=(3., 6), n=1700, starts=5, palm=(1.4, .42, 1.8), sr=(7, .8), st=(7, .7), fore=[*d, .3], aims=[(J['m1'], mc, 2.)], thumb0=(34, -18, 10, 14, 14), soft=2.4); keep('c_rung', R, t, thumb(s, R, t, q, np.array((-.044, -.012, .016)), at2=np.array((-.030, .000, .024)), prior=(32, -12, 16, 28, 30), kp=.06))
