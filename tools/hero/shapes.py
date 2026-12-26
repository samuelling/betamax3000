"""Soft and hard things, made flat (s to the right, t up, d out of the page, metres) and then laid onto him.
A piece is a dict: V points, F quads (a triangle repeats its last corner), uv in metres along the stuff it is made of, wear (0..1, edges), mat."""
from common import *
MATS = ['', 'CLOTH', 'NYLON', 'WEB', 'POLY', 'METAL', 'RUBBER', 'LENS', 'SKIN', 'BOOT', 'LOOP', 'KNIT', 'HAIR', 'EYE', 'CAMO', 'STITCH', 'FLAG', 'NAME', 'GLOVE', 'CORD', 'BAND', 'SOLE', 'SHELL', 'BRASS', 'RED', 'FOAM', 'CROSS', 'GLOW']
for i, m in enumerate(MATS):
    if m: globals()[m] = i
q_ = 1.0                                                                     # how fine: 1 close by, less further off
def quality(q): global q_; q_ = q
N_ = lambda n, lo=1: max(lo, int(round(n * q_)))
def piece(V, F, uv=None, wear=None, mat=2): V = np.asarray(V, float); return dict(V=V, F=np.asarray(F, int), uv=V[:, :2].copy() if uv is None else np.asarray(uv, float), wear=np.zeros(len(V)) if wear is None else np.broadcast_to(np.asarray(wear, float), len(V)).copy(), mat=mat)
def join(ps):
    """many pieces into one, each keeping its stuff (mat per corner)"""
    o = 0; F = []
    for p in ps: F.append(p['F'] + o); o += len(p['V'])
    m = [np.full(len(p['V']), p['mat']) if np.ndim(p['mat']) == 0 else p['mat'] for p in ps]; return dict(V=np.concatenate([p['V'] for p in ps]), F=np.concatenate(F), uv=np.concatenate([p['uv'] for p in ps]), wear=np.concatenate([p['wear'] for p in ps]), mat=np.concatenate(m))
def at(p, s=0, t=0, d=0, turn=0, k=1):
    """shifted and turned in its own plane"""
    V = p['V'] * k; c, n = np.cos(np.radians(turn)), np.sin(np.radians(turn)); V = np.stack([V[:, 0] * c - V[:, 1] * n + s, V[:, 0] * n + V[:, 1] * c + t, V[:, 2] + d], 1); return {**p, 'V': V}
def warp(p, f): return {**p, 'V': f(p['V'].copy())}
def inside_out(p): return {**p, 'F': p['F'][:, ::-1]}
def outline(w, h, r, k, m):
    """round-cornered rectangle, anticlockwise: points and the way out at each. k points a corner, m along a side"""
    r = min(r, w * .4999, h * .4999); P, N = [], []; c = [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]
    for i, (x, y, a) in enumerate(c):
        A = np.radians(np.linspace(a, a + 90, k)); q = np.c_[np.cos(A), np.sin(A)]; P += list(np.c_[x, y] + q * r); N += list(q); x2, y2, a2 = c[(i + 1) % 4]; e = np.array([x2 + r * np.cos(np.radians(a2)), y2 + r * np.sin(np.radians(a2))]); mm = m[i % 2]
        for j in range(1, mm): P.append(P[-1] * 0 + (np.array([x + r * np.cos(np.radians(a + 90)), y + r * np.sin(np.radians(a + 90))]) * (1 - j / mm) + e * j / mm)); N.append(q[-1])
    return np.array(P), np.array(N)
def ringfaces(rows, n, close=True):
    i = np.arange(n if close else n - 1); j = (i + 1) % n; return np.concatenate([np.stack([a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i], 1) for a in range(rows - 1)])
def cap(base, n, flip=False):
    """fill a ring"""
    f = [[base + i, base + i + 1, base + n - 2 - i, base + n - 1 - i] for i in range(n // 2 - 1)]
    if n % 2: k = n // 2; f.append([base + k - 1, base + k, base + k + 1, base + k + 1])
    f = np.array(f); return f[:, ::-1] if flip else f
def pad(w, h, d, r=.012, b=.004, puff=0., mat=2, k=3, m=(3, 3), rings=3, taper=0., back=False, sag=0., steps=2):
    """a pouch, a plate, a button: rounded in plan, bevelled round the edge, swollen by puff in the middle. taper: how much smaller its top is than its foot"""
    k = N_(k, 2); m = (N_(m[0]), N_(m[1])); b = min(b, d * .95, w * .45, h * .45); lim = min(w, h) / 2; rings = N_(rings, 1); st = N_(steps, 1); prof = [(0, 0, 0), (taper * (d - b), d - b, .7)]
    for i in range(1, st + 1): a = np.pi / 2 * i / st; prof.append((taper * (d - b) + b * (1 - np.cos(a)), d - b + b * np.sin(a), 1 if i < st else .45))
    o1 = prof[-1][0]
    for i in range(1, rings + 1): u = i / rings; o = o1 + (lim * .96 - o1) * u ** .85; prof.append((o, d + puff * (1 - (1 - u) ** 2), 0))
    V, U, X = [], [], []
    for o, z, e in prof: P, N = outline(max(w - 2 * o, .0004), max(h - 2 * o, .0004), max(r - o, .0002), k, m); V.append(np.c_[P, np.full(len(P), z)]); U.append(P + N * max(0, d - z)); X.append(np.full(len(P), e))
    n = len(V[0]); F = [ringfaces(len(V), n), cap((len(V) - 1) * n, n)]
    if back: F.append(cap(0, n, True))
    V = np.concatenate(V)
    if sag: V[:, 2] *= 1 + sag * np.clip(-V[:, 1] / h + .1, 0, 1)
    return piece(V, np.concatenate(F), np.concatenate(U), np.concatenate(X), mat)
def seam(w, h, r, o=.004, z=0., mat=None, k=3, m=(3, 3), wd=.0016):
    """a row of stitches, o in from the edge"""
    k, m = N_(k, 2), (N_(m[0]), N_(m[1])); a, _ = outline(w - 2 * o, h - 2 * o, max(r - o, .001), k, m); b, _ = outline(w - 2 * o - 2 * wd, h - 2 * o - 2 * wd, max(r - o - wd, .0005), k, m); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[a, a[:1]], axis=0), axis=1))]; n = len(a); a, b = np.r_[a, a[:1]], np.r_[b, b[:1]]; V = np.r_[np.c_[a, np.full(n + 1, z)], np.c_[b, np.full(n + 1, z)]]; return piece(V, ringfaces(2, n + 1, False), np.r_[np.c_[l, np.zeros(n + 1)], np.c_[l, np.ones(n + 1)]], 0, STITCH if mat is None else mat)
def binding(w, h, r, z=0., rad=.004, mat=3, k=3, m=(3, 3), hgt=1.):
    """tape folded round an edge"""
    k, m = N_(k, 2), (N_(m[0]), N_(m[1])); P, N = outline(w, h, r, k, m); n = len(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))][:-1]; A = np.radians(np.linspace(-30, 210, N_(5, 3))); V, U, X = [], [], []
    for a in A[::-1]: V.append(np.c_[P + N * (np.sin(a) * rad * .8), z + np.full(n, np.cos(a) * rad * hgt)][:, [0, 1, 2]]); U.append(np.c_[l, np.full(n, a * rad)]); X.append(np.full(n, .5 * max(0, np.sin(a))))
    F = ringfaces(len(V), n); return piece(np.concatenate(V), F, np.concatenate(U), np.concatenate(X), mat)
def molle(w, h=.025, cell=.038, bulge=.0032, mat=3, trim=None):
    """a row of webbing, sewn down every inch and a half"""
    c = max(1, int(round(w / cell))); per = max(2, N_(4, 2)); n = c * per + 1; s = np.linspace(-w / 2, w / 2, n); z = .0009 + bulge * np.abs(np.sin(np.arange(n) / per * np.pi)) ** .6; rows = [(-h/2, 0, .3), (-h/2, 1, .5), (h/2, 1, .5), (h/2, 0, .3)] if q_ > .5 else [(-h/2, 1, .3), (h/2, 1, .3)]
    V = np.concatenate([np.c_[s, np.full(n, t), z * u] for t, u, _ in rows]); U = np.concatenate([np.c_[s, np.full(n, t + (0 if u else np.sign(t) * .003))] for t, u, _ in rows]); X = np.concatenate([np.full(n, e) for *_, e in rows]); F = ringfaces(len(rows), n, False); return piece(V, F, U, X, mat)
def strap(path, side, up, w, th=.0022, mat=3, u0=0., wear=.35):
    """webbing along a line in space: side says which way its width runs, up which way it faces"""
    P, S_, U_ = np.asarray(path, float), np.asarray(side, float), np.asarray(up, float); n = len(P); w = np.broadcast_to(w, n)[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] + u0; sec = [(-.5, 0, 0), (-.5, .8, wear), (-.46, 1, wear), (.46, 1, wear), (.5, .8, wear), (.5, 0, 0)] if q_ > .5 else [(-.5, 0, 0), (-.48, 1, wear), (.48, 1, wear), (.5, 0, 0)]
    V = np.concatenate([P + S_ * w * a + U_ * th * b for a, b, _ in sec]); uv = np.concatenate([np.c_[l, a * w[:, 0]] for a, b, _ in sec]); F = ringfaces(len(sec), n, False); f = F[(len(sec) // 2 - 1) * (n - 1):(len(sec) // 2) * (n - 1)]; g = np.cross(V[f[:, 2]] - V[f[:, 0]], V[f[:, 3]] - V[f[:, 1]]); F = F if (g * np.broadcast_to(U_, P.shape)[:-1]).sum() > 0 else F[:, ::-1]; return piece(V, F, uv, np.concatenate([np.full(n, e) for *_, e in sec]), mat)
def frame_along(P):
    """directions along a line, turning as little as possible"""
    P = np.asarray(P, float); T_ = nz(np.gradient(P, axis=0)); a = np.array([0, 0, 1.]) if abs(T_[0][2]) < .8 else np.array([1., 0, 0]); A = [nz(np.cross(T_[0], a))]
    for i in range(1, len(P)): v = A[-1] - T_[i] * A[-1].dot(T_[i]); A.append(nz(v))
    A = np.array(A); return T_, A, np.cross(T_, A)
def tube(P, r, n=8, mat=19, ends=True, wear=.2):
    P = np.asarray(P, float); n = N_(n, 4); T_, A, B_ = frame_along(P); r = np.broadcast_to(r, len(P)); a = 2 * np.pi * np.arange(n) / n; V = (P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B_[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack([np.repeat(l, n), np.tile(a, len(P)) * np.repeat(r, n)], 1); F = ringfaces(len(P), n)
    if ends: F = np.concatenate([F, cap(0, n, True), cap((len(P) - 1) * n, n)])
    return piece(V, F, uv, wear, mat)
def turned(prof, n=16, mat=4, wear=None):
    """on a lathe: prof (radius, height) from bottom to top, axis = d"""
    n = N_(n, 6); a = 2 * np.pi * np.arange(n) / n; V = np.concatenate([np.c_[np.cos(a) * r, np.sin(a) * r, np.full(n, z)] for r, z in prof]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; uv = np.concatenate([np.c_[a * max(r for r, _ in prof), np.full(n, q)] for q in l]); F = np.concatenate([ringfaces(len(prof), n), cap((len(prof) - 1) * n, n)]); return piece(V, F, uv, .4 if wear is None else np.repeat(wear, n), mat)
def box(w, h, d, b=.0015, mat=4, wear=1.): p = pad(w, h, d, r=min(b * 1.6, w * .49, h * .49), b=b, mat=mat, k=2, m=(1, 1), rings=1, back=True, steps=1); p['wear'] *= wear; return p
def buckle(w=.030, mat=4):
    """a side-release buckle, closed"""
    return join([box(w * 1.12, w * .62, .0062, .0018, mat), at(box(w * .92, w * .52, .0052, .0016, mat), 0, w * .52, .0004)] + [at(box(w * .16, w * .40, .0050, .0014, mat), x * w * .56, w * .20, .0008) for x in (-1, 1)] + [at(box(w * 1.0, w * .10, .0040, .0012, mat), 0, y * w, .0) for y in (-.42, .92)])
def tag(w, h, mat=16, z=.0012, r=.003): return pad(w, h, z, r=r, b=.0005, mat=mat, k=2, m=(max(2, int(w / .011)), max(2, int(h / .013))), rings=3, steps=1)          # it has to follow what it is sewn on
def magazine(L=.055, w=.064, d=.024, mat=4):
    """the foot of a rifle magazine as it stands out of a pouch"""
    p = [box(w, L, d, .003, mat)]
    for i in range(int(4 * min(1, q_ + .3))): p.append(at(box(w * 1.012, .0040, d * 1.035, .0008, mat), 0, -L / 2 + .012 + i * .0095, -d * .017))
    p.append(at(box(w * 1.10, .011, d * 1.16, .0028, mat), 0, L / 2 + .004, -d * .08)); p.append(at(box(w * .55, .003, d * .5, .001, mat), 0, L / 2 + .0105, d * .25)); return join(p)
def bungee(pts, r=.0022, mat=19): return tube(spline(pts, N_(5, 2)), r, 6, mat)
def spline(P, k=6):
    """through the points, smoothly"""
    P = np.asarray(P, float); n = len(P); k = max(1, int(k)); o = []
    for i in range(n - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for j in range(k): u = j / k; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [P[-1]])
class Skin:
    """a smoothed surface round an axis A..B, felt from outside: P(angle, t, d). Angle 0 is ahead, + toward his left; t metres from A"""
    def __init__(s, bvh, A, B, front=(0, 0, 1), reach=.4, nt=48, na=96, blur=(2, 2), top=None):
        from mathutils import Vector; from scipy.ndimage import gaussian_filter
        s.A = np.asarray(A, float); s.L = np.linalg.norm(np.asarray(B) - s.A); s.ax = (np.asarray(B) - s.A) / s.L; f = np.asarray(front, float); s.f = nz(f - s.ax * f.dot(s.ax)); s.l = np.cross(s.ax, s.f); s.l = s.l if s.l[0] >= 0 else -s.l; s.flip = np.cross(s.l, s.ax).dot(s.f) < 0; s.nt, s.na = nt, na; R = np.full((nt, na), np.nan)
        for i in range(nt):
            c = s.A + s.ax * s.L * i / (nt - 1)
            for j in range(na):
                a = 2 * np.pi * j / na; dr = s.f * np.cos(a) + s.l * np.sin(a); h = bvh.ray_cast(Vector(c + dr * reach), Vector(-dr), reach)
                if h[0] is not None: R[i, j] = np.linalg.norm(np.array(h[0]) - c)
        for i in range(nt):
            b = np.isnan(R[i]); 
            if b.all(): R[i] = R[i - 1] if i else .1
            elif b.any(): R[i, b] = np.interp(np.nonzero(b)[0], np.nonzero(~b)[0], R[i, ~b], period=na)
        s.raw = R; s.R = gaussian_filter(R, blur, mode=('nearest', 'wrap'))
        if top: s.R = np.maximum(s.R, gaussian_filter(R, top, mode=('nearest', 'wrap')))
    def r(s, a, t):
        x = np.clip(t / s.L * (s.nt - 1), 0, s.nt - 1.001); i = x.astype(int); fx = x - i; y = np.mod(a / (2 * np.pi) * s.na, s.na); j = y.astype(int) % s.na; fy = y - np.floor(y); k = (j + 1) % s.na; R = s.R; return (R[i, j] * (1 - fy) + R[i, k] * fy) * (1 - fx) + (R[i + 1, j] * (1 - fy) + R[i + 1, k] * fy) * fx
    def P(s, a, t, d=0.): a, t, d = np.broadcast_arrays(*[np.asarray(q, float) for q in (a, t, d)]); r = s.r(a, t) + d; return s.A + s.ax * t[..., None] + (s.f * np.cos(a)[..., None] + s.l * np.sin(a)[..., None]) * r[..., None]
    def lay(s, p, a0, t0, d0=0., stiff=0., turn=0.):
        """a flat piece at an angle (degrees) and a height. stiff: how much it refuses to follow the curve"""
        p = at(p, turn=turn); V = p['V']; a0 = np.radians(a0); rr = float(s.r(np.array(a0), np.array(t0))) + .008; sg = 1; cur = s.P(a0 + sg * V[:, 0] / rr, t0 + V[:, 1], V[:, 2] + d0); F = p['F']
        if stiff > 0:
            o = s.P(a0, t0, d0); e = .02; e1 = nz(s.P(a0 + e / rr, t0, d0) - s.P(a0 - e / rr, t0, d0)); e2 = s.P(a0, t0 + e, d0) - s.P(a0, t0 - e, d0); e2 = nz(e2 - e1 * e1.dot(e2)); e3 = np.cross(e1, e2); e3 = e3 if e3.dot(s.P(a0, t0, d0 + .1) - o) > 0 else -e3; cur = cur * (1 - stiff) + (o + V[:, :1] * e1 + V[:, 1:2] * e2 + V[:, 2:3] * e3) * stiff
        # his left is to the right as he is looked at from outside only if the frame says so
        out = np.cross(cur[F[:, 1]] - cur[F[:, 0]], cur[F[:, 2]] - cur[F[:, 0]]); g = np.cross(p['V'][F[:, 1]] - p['V'][F[:, 0]], p['V'][F[:, 2]] - p['V'][F[:, 0]]); c = s.P(a0, t0, d0 + .1) - s.P(a0, t0, d0); m = np.abs(g[:, 2]) > 1e-9
        if m.any() and np.sign((out[m] @ c) * g[m, 2]).mean() < 0: F = F[:, ::-1]
        return {**p, 'V': cur, 'F': F}
    def band(s, t0, h, th=.0022, d0=.0005, a0=-180., a1=180., na=64, mat=3, slope=None, wave=0.):
        """webbing right round, or part of the way"""
        full = a1 - a0 > 359.9; n = N_(na, 14); A = np.radians(np.linspace(a0, a1, n + 1)); sl = 0 if slope is None else slope(A); mid = s.P(A, t0 + sl, d0); rr = s.r(A, np.full(n + 1, t0)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; sec = [(-.5, -.3, 0), (-.5, .8, .4), (-.45, 1, .5), (.45, 1, .5), (.5, .8, .4), (.5, -.3, 0)] if q_ > .5 else [(-.5, -.3, 0), (-.47, 1, .3), (.47, 1, .3), (.5, -.3, 0)]
        V = np.concatenate([s.P(A, t0 + sl + h * u, d0 + th * v) for u, v, _ in sec]); uv = np.concatenate([np.c_[l, np.full(n + 1, u * h)] for u, v, _ in sec]); F = ringfaces(len(sec), n + 1, False); p = piece(V, F, uv, np.concatenate([np.full(n + 1, e) for *_, e in sec]), mat); c = s.P(A[n // 2], t0, .1) - s.P(A[n // 2], t0, 0); f = F[(len(sec) // 2 - 1) * n + n // 2]; g = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if g.dot(c) < 0: p['F'] = F[:, ::-1]
        return p
def rigid(p, o, x, y, z=None):
    """set down in a frame of its own"""
    x, y = nz(np.asarray(x, float)), nz(np.asarray(y, float)); z = np.cross(x, y) if z is None else nz(np.asarray(z, float)); V = np.asarray(o) + p['V'][:, :1] * x + p['V'][:, 1:2] * y + p['V'][:, 2:3] * z; F = p['F'] if np.cross(x, y).dot(z) > 0 else p['F'][:, ::-1]; return {**p, 'V': V, 'F': F}
def bent(R, o, up=(0, 1, 0), tilt=0., back=False):
    """the curved face of a plate: a flat piece -> lying on it. R how round it is, o its middle"""
    o = np.asarray(o, float); c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); k = -1 if back else 1
    def f(p, stiff=0.):
        V = p['V']; a = V[:, 0] / R; d = V[:, 2]; x = (R + d) * np.sin(a); z = (R + d) * np.cos(a) - R
        if stiff: a0 = V[:, 0].mean() / R; m = V[:, 0].mean(); x2 = R * np.sin(a0) + (V[:, 0] - m) * np.cos(a0) + d * np.sin(a0); z2 = R * np.cos(a0) - R - (V[:, 0] - m) * np.sin(a0) + d * np.cos(a0); x, z = x * (1 - stiff) + x2 * stiff, z * (1 - stiff) + z2 * stiff
        y = V[:, 1]; Y, Z_ = y * c + z * s, z * c - y * s; q = np.stack([x * k, Y, Z_ * k], 1) + o; return {**p, 'V': q}      # seen from outside, s runs to the right: to his left in front, to his right behind
    return f
def bvh(V, F):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    return BVHTree.FromPolygons([Vector(v) for v in np.asarray(V).tolist()], [list(dict.fromkeys(f)) for f in np.asarray(F).tolist()])
