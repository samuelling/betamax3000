"""His head: four men, their eyes, what they pull over their faces, and what they wear on top. build(q) -> parts, like kit.py; heads() -> the four faces, point for point the same mesh."""
import sys, bpy, gzip, os; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import shapes as SH
from scipy.ndimage import gaussian_filter, gaussian_filter1d; from scipy.spatial import cKDTree; from mathutils import Vector
MH = '/home/claude/raw/mha/mpfb2/src/mpfb/data/targets/'; OBJ = '/home/claude/raw/mh/base.obj'
F_, G_ = body['F'], body['G']; V0, BW = body['V0'], body['W']; HW = BW[:, ix['head']] + BW[:, ix['neck']]
def target(p, n):
    f = MH + p + '.target.gz'; o = np.zeros((n, 3))
    for l in gzip.open(f, 'rt'):
        if l[0] != '#' and l.strip(): a = l.split(); o[int(a[0])] += [float(a[1]), float(a[2]), float(a[3])]
    return o
BASE = {'macrodetails/universal-male-young-maxmuscle-averageweight': .55, 'macrodetails/universal-male-young-averagemuscle-averageweight': .45, 'macrodetails/caucasian-male-young': 1.}
def both(p, w): return {p.replace('?', s): w for s in 'lr'}
MEN = [
  {**{'macrodetails/universal-male-young-maxmuscle-averageweight': .40, 'macrodetails/universal-male-young-averagemuscle-averageweight': .32, 'macrodetails/universal-male-old-averagemuscle-averageweight': .28, 'macrodetails/caucasian-male-young': .72, 'macrodetails/caucasian-male-old': .28, 'chin/chin-width-incr': .45, 'chin/chin-prominent-incr': .35, 'nose/nose-hump-incr': .45, 'eyebrows/eyebrows-trans-down': .45, 'head/head-square': .35}, **both('cheek/?-cheek-bones-incr', .5), **both('cheek/?-cheek-volume-decr', .35)},
  {**{'macrodetails/universal-male-young-maxmuscle-averageweight': .52, 'macrodetails/universal-male-young-averagemuscle-averageweight': .38, 'macrodetails/universal-male-old-averagemuscle-averageweight': .10, 'macrodetails/african-male-young': .90, 'macrodetails/african-male-old': .10, 'chin/chin-width-incr': .25, 'head/head-oval': .3}, **both('cheek/?-cheek-bones-incr', .35)},
  {**{'macrodetails/universal-male-young-maxmuscle-averageweight': .30, 'macrodetails/universal-male-young-averagemuscle-averageweight': .25, 'macrodetails/universal-male-old-averagemuscle-averageweight': .45, 'macrodetails/caucasian-male-young': .55, 'macrodetails/caucasian-male-old': .45, 'chin/chin-width-incr': .7, 'chin/chin-height-incr': .3, 'nose/nose-scale-horiz-incr': .4, 'eyebrows/eyebrows-trans-down': .6, 'head/head-square': .6}, **both('cheek/?-cheek-bones-incr', .3)},
  {**{'macrodetails/universal-male-young-maxmuscle-averageweight': .50, 'macrodetails/universal-male-young-averagemuscle-averageweight': .40, 'macrodetails/universal-male-old-averagemuscle-averageweight': .10, 'macrodetails/asian-male-young': .55, 'macrodetails/caucasian-male-young': .45, 'chin/chin-width-incr': .4, 'head/head-oval': .25}, **both('cheek/?-cheek-bones-incr', .6)}]
def heads():
    """each man's points, all of the body, changed only from the collar up"""
    f = W + '/men.npz'
    if os.path.exists(f): return np.load(f)['M']
    n = len(V0); O = np.array([[float(x) for x in l.split()[1:4]] for l in open(OBJ) if l.startswith('v ')]); bs = sum(target(p, n) * w for p, w in BASE.items()); k = 1.80 / np.ptp((O + bs)[np.unique(F_[G_ == 'body']), 1]); m = ss(.25, .85, HW)[:, None]; M = []; e = np.unique(F_[G_ == 'helper-l-eye'])
    for man in MEN: d = (sum(target(p, n) * w for p, w in man.items()) - bs) * k; nk = np.average(d, axis=0, weights=np.exp(-((V0[:, 1] - 1.575) / .015) ** 2) * (HW > .5)); d = d - nk; M.append(V0 + np.clip(d, -.03, .03) * m)
    M = np.array(M); np.savez(f, M=M); return M
def uvs():
    """MakeHuman's own unwrapping: corner by corner"""
    vt, fu = [], []
    for l in open(OBJ):
        if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '): a = [int(x.split('/')[1]) - 1 for x in l.split()[1:]]; fu.append(a if len(a) == 4 else a[:3] + [a[2]])
    return np.array(vt), np.array(fu)
HF = np.nonzero((G_ == 'body') & (HW[F_] > .35).all(1) & (V0[F_][:, :, 1].min(1) > 1.480))[0]
def eye(c, r=.0167, front=76, tilt=7):
    """as much of an eye as anybody sees, looking a little down, where the lids are open. uv: from the middle of the pupil, 1 at the widest"""
    n, m = N_(20, 10), N_(9, 5); a = 2 * np.pi * np.arange(n) / n; V, U = [], []
    for i in range(m + 1): t = np.radians(front) * (i / m) ** .9 + 1e-4; b = .0008 * np.exp(-(np.degrees(t) / 19.) ** 4); V.append(c + np.c_[np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.full(n, np.cos(t))] * (r + b) @ rot([1, 0, 0], tilt).T); U.append(np.c_[np.cos(a), np.sin(a)] * np.sin(t))
    return piece(np.concatenate(V), np.concatenate([ringfaces(m + 1, n)[:, ::-1], cap(0, n, False)]), np.concatenate(U), 0, EYE)
class Head:
    def __init__(k):
        k.M = heads(); k.V = k.M.mean(0); f = F_[(G_ == 'body') & (HW[F_] > .3).all(1)]; hv = np.unique(f); hull = k.M.max(0) * 0 + V0; k.C = np.array([0, 1.688, .045]); k.b = bvh(k.V, F_[(G_ == 'body')]); k.parts = []; na, ne = 120, 80; k.na, k.ne = na, ne; R = np.zeros((ne, na)); bs = [bvh(m, f) for m in k.M]
        for i in range(ne):
            e = np.radians(-65 + 155 * i / (ne - 1))
            for j in range(na):
                a = 2 * np.pi * j / na; d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
                for b in bs:
                    h = b.ray_cast(Vector(k.C + d * .35), Vector(-d), .35)
                    if h[0] is not None: R[i, j] = max(R[i, j], np.linalg.norm(np.array(h[0]) - k.C))
        k.R = np.maximum(R, .06); sm = lambda s: gaussian_filter(k.R, s, mode=('nearest', 'wrap')); k.Rs = np.maximum(sm((7, 9)), sm((3, 3)) - .001); k.Rm = sm((1.6, 1.6)); a = 2 * np.pi * np.arange(na) / na; e = np.radians(-65 + 155 * np.arange(ne) / (ne - 1)); D = np.stack([np.sin(a)[None] * np.cos(e)[:, None], np.repeat(np.sin(e)[:, None], na, 1), np.cos(a)[None] * np.cos(e)[:, None]], -1); up = np.broadcast_to(e[:, None] > np.radians(12), k.Rs.shape); P = D * k.Rs[..., None]; A = np.c_[P[up] ** 2 * [1, 1, 1], P[up] * [0, 0, 1]][:, [0, 1, 2, 5]]; x = np.linalg.lstsq(A, np.ones(len(A)), rcond=None)[0]; q = (D ** 2 @ x[:3]); l = D[..., 2] * x[3]; E = (-l + np.sqrt(l * l + 4 * q)) / (2 * q); k.Rh = np.maximum(.35 * k.Rs + .65 * E, k.Rs - .004)          # a helmet is rounder than a head
    def S(k, a, e, d, R=None):
        R = k.Rh if R is None else R; a, e, d = np.broadcast_arrays(*[np.asarray(q, float) for q in (a, e, d)]); x = np.clip((np.degrees(e) + 65) / 155 * (k.ne - 1), 0, k.ne - 1.001); i = x.astype(int); fx = x - i; q = np.mod(a / (2 * np.pi) * k.na, k.na); j = q.astype(int) % k.na; fy = q - np.floor(q); m = (j + 1) % k.na; r = (R[i, j] * (1 - fy) + R[i, m] * fy) * (1 - fx) + (R[i + 1, j] * (1 - fy) + R[i + 1, m] * fy) * fx + d; return k.C + np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], -1) * r[..., None]
    def add(k, name, ps, group, w=None):
        p = join(ps); o = np.zeros((len(p['V']), 24)); o[:, ix['head']] = 1; k.parts.append(dict(name=name, group=group, p=p, W=o if w is None else w(p['V'])))
    def neck(k, V): t = ss(1.50, 1.615, V[:, 1] + .10 * (V[:, 2] - .04)); c = ss(1.515, 1.455, V[:, 1]); o = np.zeros((len(V), 24)); o[:, ix['chest']] = c * .8; o[:, ix['neck']] = (1 - t) * (1 - c * .8); o[:, ix['head']] = t * (1 - c * .8); return o / o.sum(1, keepdims=True)
    # ------------------------------------------------------------------------------------------------ helmet and headset
    def helmet(k):
        th = .0225; rim = lambda a: np.radians(np.interp(np.abs(np.degrees(np.arctan2(np.sin(a), np.cos(a)))), [0, 30, 52, 66, 84, 104, 118, 134, 152, 180], [17.5, 17, 16.5, 19, 24, 23.5, 13, -4, -11, -13])); N, M = N_(84, 24), N_(22, 7); A = 2 * np.pi * np.arange(N) / N; A0 = rim(A); A0 = gaussian_filter1d(A0, 1.4 * SH.q_ + .3, mode='wrap'); V, U = [], []
        put = lambda q, a, e, d=0., tr=0., st=1.: k.lay(q, a, e, th + d, tr, st)
        for i in range(M):
            f = i / (M - 1); e = np.pi / 2 - (np.pi / 2 - A0) * f ** .9; V.append(k.S(A, np.minimum(e, np.pi / 2 - 1e-3), th + .0012 * np.sin(A * 9 + f * 14) * np.sin(f * 11) * ss(.15, .4, f) * ss(1, .8, f))); r = (np.pi / 2 - e) * .125; U.append(np.c_[np.sin(A) * r, np.cos(A) * r])
        F = ringfaces(M, N); it = [piece(np.concatenate(V), np.concatenate([F, cap(0, N, True)]), np.concatenate(U), 0, CAMO)]; g = it[0]; c = g['V'][F[N * 2]]; nn = np.cross(c[1] - c[0], c[2] - c[0])
        if nn.dot(c[0] - k.C) < 0: it[0] = {**g, 'F': g['F'][:, ::-1]}
        E = np.concatenate([k.S(A, A0, th + .0006), k.S(A, A0 + .010, th - .0105), k.S(A, A0 + .30, th - .011)]); q = piece(E, ringfaces(3, N), np.c_[np.tile(A * .1, 3), np.repeat([0, .01, .05], N)], .2, FOAM); c = q['V'][q['F'][N]]; nn = np.cross(c[1] - c[0], c[2] - c[0]); it.append(q if nn.dot(c[0] - k.C) < 0 else {**q, 'F': q['F'][:, ::-1]}); Rm = k.S(np.r_[A, A[:1]], np.r_[A0, A0[:1]] - .008, th - .004); it.append(tube(Rm, .0032, 7, RUBBER, ends=False))
        line = lambda a, e, d, w, mat, h=.0012, u=0: k.ribbon(a, e, th + d, w, mat, h)
        t = np.linspace(0, 1, N_(26, 8)); 
        for s in (-1, 1): ang = np.radians(s * np.interp(t, [0, .5, 1], [22, 38, 158])); el = np.radians(np.interp(t, [0, .25, .5, .8, 1], [22, 58, 70, 48, 2])); it.append(line(ang, el, .0030, .0030, STITCH, .0006))
        for s in (-1, 1):
            # the rail
            t = np.linspace(0, 1, N_(26, 9)); az = np.radians(s * (58 + 84 * t)); el = rim(az) + np.radians(np.interp(t, [0, .2, .6, 1], [6.5, 8.5, 9.5, 10.5])); it.append(line(az, el, .0030, .0215, POLY, .0070)); it.append(line(az[1:-1], el[1:-1], .0098, .0070, POLY, .0028))
            for u in (.06, .50, .95): i = int(u * (len(t) - 1)); it.append(put(turned([(.0058, 0), (.0058, .0022), (.0042, .0034)], 12, METAL), np.degrees(az[i]), np.degrees(el[i]), .0088))
            it.append(put(tag(.078, .046, LOOP, .0014), s * 96, 60, .001, st=.0)); it.append(put(tag(.046, .030, CROSS if s > 0 else FLAG, .0012), s * 96, 60, .0026, st=.0))
        # in front: the plate the night vision hangs on, and two cords that hold it
        for q, e, d in ((pad(.058, .056, .0060, r=.010, b=.0022, mat=POLY, m=(3, 3), rings=2), 40, .0005), (box(.034, .036, .0062, .0020, METAL), 41, .0060), (box(.020, .022, .0050, .0015, POLY), 41, .0115)): it.append(put(q, 0, e, d))
        for x, y in ((-.020, .018), (.020, .018), (0, -.020)): it.append(put(at(turned([(.0036, 0), (.0036, .0016), (.0026, .0024)], 10, METAL), x, y), 0, 40, .0060))
        for s in (-1, 1): ang = np.radians(np.linspace(s * 12, s * 60, 12)); el = np.radians(np.linspace(33, 31, 12) + 3 * np.sin(np.linspace(0, np.pi, 12))); it.append(tube(k.S(ang, el, th + .0035), .0021, 6, CORD))
        it.append(put(tag(.100, .055, LOOP, .0014), 0, 68, .0012, st=0.)); it.append(put(pad(.030, .058, .015, r=.006, b=.004, mat=POLY, m=(1, 3), rings=1), 0, 84, .0020, tr=0)); it.append(put(at(turned([(.0075, 0), (.0075, .003), (.004, .006)], 12, GLOW), 0, .012, .0148), 0, 84, .0020))
        for q in (pad(.098, .052, .021, r=.010, b=.008, puff=.003, mat=NYLON, m=(5, 2), rings=2), seam(.098, .052, .010, o=.009, z=.0212, m=(5, 2)), at(tag(.084, .034, LOOP), 0, 0, .0235), at(tag(.066, .020, NAME), 0, 0, .0249)): it.append(put(q, 180, 21, .001, st=.35))
        cab = spline([k.S(np.radians(98), np.radians(6), .030), k.S(np.radians(118), np.radians(14), th + .006), k.S(np.radians(140), np.radians(24), th + .004), k.S(np.radians(166), np.radians(30), th + .006), k.S(np.radians(180), np.radians(34), th + .008)], N_(6, 2)); it.append(tube(cab, .0021, 6, RUBBER))
        k.add('helmet', it, 'helmet')
        # the headset on its arms, and its microphone
        it = []; R = k.Rm
        for s in (-1, 1):
            e = k.S(np.radians(s * 97), np.radians(-3.5), 0., R); o = np.array([e[0] * 1.0, 1.674, .036]); fr = lambda q, dx=0., dy=0., dz=0.: rigid(q, o + [s * dx, dy, dz], (0, 0, -s), (0, 1, .10), (s, .0, 0))
            it += [fr(pad(.066, .090, .014, r=.030, b=.007, puff=0, mat=RUBBER, k=5, m=(1, 2), rings=1, back=True), -.006), fr(pad(.060, .084, .024, r=.027, b=.010, puff=.003, mat=POLY, k=5, m=(1, 2), rings=2), .007), fr(pad(.036, .056, .0035, r=.015, b=.0015, mat=SHELL, k=4, m=(1, 2), rings=1), .0325), fr(box(.012, .018, .010, .003, RUBBER), .022, -.018, .0), fr(turned([(.006, 0), (.006, .006), (.005, .007)], 12, RUBBER), .030, .022, -s * 0)]
            az = np.radians(s * 88); tp = k.S(az, rim(az) + np.radians(9), th + .008); it.append(tube(spline([o + [s * .026, .032, .012], o + [s * .034, .058, .012], (tp + o + [s * .034, .075, .010]) / 2, tp], N_(5, 2)), .0030, 7, METAL)); it.append(rigid(box(.016, .026, .010, .003, POLY), tp, (0, 0, -s), (0, 1, 0), (s, 0, 0)))
            if s > 0: ch = k.S(np.radians(12), np.radians(-31), .016, R); m0 = o + [.022, -.030, .018]; it.append(tube(spline([m0, m0 + [.004, -.012, .030], k.S(np.radians(48), np.radians(-34), .022, R), ch], N_(6, 3)), .0022, 7, RUBBER)); it.append(rigid(at(pad(.020, .014, .012, r=.006, b=.005, mat=FOAM, k=3, m=(1, 1), rings=1, back=True), 0, 0, -.006), ch, (1, 0, .3), (0, 1, 0), (-.2, .1, 1)))
        k.add('headset', it, 'helmet')
        # the chin strap lies on his face, or on what he wears over it
        it = []
        for s in (-1, 1):
            a = np.linspace(0, 1, N_(22, 8)); f = lambda A_, E_, d: k.ribbon(np.radians(s * np.interp(a, np.linspace(0, 1, len(A_)), A_)), np.radians(np.interp(a, np.linspace(0, 1, len(E_)), E_)), d, .016, WEB, .0018, R=R); it.append(f([70, 71, 70, 66, 58, 45, 26, 8], [20, 6, -10, -24, -36, -45, -51, -53], .0065)); it.append(f([132, 124, 112, 98, 84, 72, 63], [0, -9, -17, -23, -28, -32, -35], .0070)); it.append(k.lay(buckle(.018), s * 64, -31, .0090, 0, 1., R=R))
        it.append(k.lay(pad(.050, .026, .0055, r=.012, b=.003, puff=.001, mat=RUBBER, k=4, m=(5, 2), rings=2), 0, -50, .0065, 0, .15, R=R)); k.add('chin', it, 'helmet')
    def lay(k, p, a, e, d, tr=0., st=1., R=None):
        """a flat piece on the round of his head"""
        p = at(p, turn=tr); V = p['V']; a0, e0 = np.radians(a), np.radians(e); r = np.linalg.norm(k.S(a0, e0, d, R) - k.C); cur = k.S(a0 + V[:, 0] / (r * max(np.cos(e0), .12)), np.clip(e0 + V[:, 1] / r, -1.5, 1.5), V[:, 2] + d, R)
        o = k.S(a0, e0, d, R); h = .03; e1 = nz(k.S(a0 + h, e0, d, R) - k.S(a0 - h, e0, d, R)); e2 = k.S(a0, e0 + h, d, R) - k.S(a0, e0 - h, d, R); e2 = nz(e2 - e1 * e1.dot(e2)); fl = o + V[:, :1] * e1 + V[:, 1:2] * e2 + V[:, 2:3] * np.cross(e1, e2)
        if abs(e) > 74: st = 1.
        return {**p, 'V': cur * (1 - st) + fl * st}
    def ribbon(k, a, e, d, w, mat, h=.0012, R=None):
        P = k.S(a, e, d, R); up = nz(P - k.C); T_ = nz(np.gradient(P, axis=0)); sd = nz(np.cross(T_, up)); up = np.cross(sd, T_); p = strap(P, sd, up, w, h, mat=mat, wear=.6 if mat == POLY else .25); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if mat == STITCH: m = len(p['V']) // len(P); p['uv'] = np.c_[np.tile(l, m), np.repeat(np.linspace(0, 1, m), len(P))]
        return p
    # ------------------------------------------------------------------------------------------------ over his eyes
    def glasses(k):
        R = k.Rm; n, m = N_(40, 14), N_(8, 4); u = np.linspace(-1, 1, n + 1); v = np.linspace(0, 1, m + 1); it = []; az = np.radians(u * 60); nose = np.exp(-(u / .105) ** 2); up, lo = np.radians(6.0 - 1.4 * np.abs(u) ** 3), np.radians(-13.5 + 9.0 * nose + 4.5 * np.abs(u) ** 4); ell = lambda a, e, d: np.stack([np.sin(a) * (.0935 + d), 1.6885 + np.tan(e) * .115 + 0 * a, .064 + np.cos(a) * (.1115 + d) - .012 * np.maximum(-np.tan(e), 0) / .25], -1); E = lo[:, None] * (1 - v) + up[:, None] * v; A = np.repeat(az[:, None], m + 1, 1); P = ell(A, E, .0); f = lambda P, mat, w: piece(P.reshape(-1, 3), np.stack([(np.arange(n)[:, None] * (m + 1) + np.arange(m)).ravel()] * 4, 1) + [0, m + 1, m + 2, 1], np.stack([A * .09, E * .1], -1).reshape(-1, 2), w, mat); it.append(f(P, LENS, 0)); q = f(ell(A, E, -.0016), LENS, 0); it.append({**q, 'F': q['F'][:, ::-1]}); top = ell(az, up, -.0006); it.append(tube(top, .0021, 6, POLY)); it.append(tube(ell(az, lo, -.0006), .0008, 4, LENS))
        for s in (-1, 1): a = ell(np.radians(s * 60), np.radians(3.2), -.001); it.append(tube(spline([a, a + [s * .001, .002, -.030], k.S(np.radians(s * 92), np.radians(3.5), .006, R) + [0, .004, 0], k.S(np.radians(s * 112), np.radians(-1), .005, R)], N_(4, 2)), [.0026] * 1 + [.0022] * (3 * N_(4, 2)), 6, POLY)); it.append(rigid(box(.012, .008, .005, .0015, POLY), a, (0, 0, -s), (0, 1, 0), (s, 0, 0)))
        k.add('glasses', it, 'glasses')
    def goggles(k, up=False):
        """ski-goggle shaped, on his eyes or pushed up on the helmet"""
        n, m = N_(44, 16), N_(12, 5); u = np.linspace(-1, 1, n + 1); v = np.linspace(-1, 1, m + 1); U, V_ = np.meshgrid(u, v, indexing='ij'); nose = np.exp(-(U / .15) ** 2); lo, hi = -.038 + .017 * nose + .006 * np.abs(U) ** 4, .030 - .006 * np.abs(U) ** 4; H = lo + (hi - lo) * (V_ + 1) / 2; az = np.radians(U * 62); sh = lambda d, kx=1.: np.stack([np.sin(az) * (.090 + d) * kx, 1.692 + H * (1 + d * 2), .058 + np.cos(az) * (.104 + d) - .010 * V_ ** 2 * 0 - .006 * np.maximum(V_, 0)], -1); fr = np.maximum(np.abs(U) ** 9, np.abs(V_) ** 7); d = np.where(fr > .42, .017, .0125) ; P = sh(d); idx = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); fm = (fr[:-1, :-1] + fr[1:, 1:]).reshape(-1) / 2; uv = np.stack([az * .1, H], -1).reshape(-1, 2); it = [piece(P.reshape(-1, 3), F[fm <= .42], uv, 0, LENS), piece(P.reshape(-1, 3), F[fm > .42], uv, .3, SHELL)]; b = sh(np.full_like(U, -.006), .985); ring = np.r_[idx[:, 0], idx[-1, 1:], idx[::-1, -1][1:], idx[0, ::-1][1:-1]]; a_, b_ = P.reshape(-1, 3)[ring], b.reshape(-1, 3)[ring]; L = len(ring); s_ = piece(np.r_[a_, b_], ringfaces(2, L)[:, ::-1], np.r_[np.c_[np.arange(L) * .008, np.zeros(L)], np.c_[np.arange(L) * .008, np.full(L, .02)]], .2, FOAM); it.append(s_); w0 = -1.
        A = np.radians(np.linspace(58, 302, N_(40, 14))); E = np.radians(np.interp(np.degrees(A), [58, 100, 180, 260, 302], [2, 7, 9, 7, 2]))
        if up:
            up_ = lambda V: k.S(np.arctan2(V[:, 0] / .090, np.maximum((V[:, 2] - .058) / .104, .05)) * 1.02, np.radians(60) + (V[:, 1] - 1.692) / .128, .0225 + .006 + np.maximum(0, np.hypot(V[:, 0], (V[:, 2] - .058) * .87) - .080) * .9); it = [{**p, 'V': up_(p['V'])} for p in it]; E = np.radians(np.interp(np.degrees(A), [58, 100, 180, 260, 302], [57, 50, 27, 50, 57])); it.append(k.ribbon(A, E, .0265, .036, WEB, .0022)); k.add('goggles_up', it, 'gogup')
        else: it.append(k.ribbon(A, E, .0075, .036, WEB, .0022, R=k.Rs)); k.add('goggles', it, 'goggles')
    def nvg(k):
        """night vision, swung up out of the way"""
        th = .0225; o = k.S(0., np.radians(41), th + .016); n = nz(o - k.C); up_ = np.array([0, 1., 0]) - n * n[1]; up_ = nz(up_); it = [rigid(box(.026, .030, .030, .004, POLY), o, np.cross(up_, n), up_, n), rigid(at(box(.018, .046, .016, .003, POLY), 0, .012, .026), o, np.cross(up_, n), up_, n)]; c = o + n * .046 + up_ * .030; ax = nz(up_ * .92 + n * .40); x = np.cross(up_, n); w = np.cross(ax, x); it.append(rigid(box(.088, .022, .026, .005, POLY), c - ax * .010, x, w, ax))
        for s in (-1, 1):
            for q, d in ((turned([(.0150, 0), (.0190, .004), (.0190, .020), (.0165, .024), (.0165, .044), (.0195, .047), (.0195, .064), (.0175, .067)], 22, POLY), -.030), (turned([(.0168, 0), (.0168, .0008)], 22, LENS), .0365), (turned([(.0140, 0), (.0168, .003), (.0168, .012), (.0125, .014)], 20, RUBBER), -.041)): it.append(rigid(q, c + x * s * .0325 + ax * d, x, w, ax))
            it.append(rigid(turned([(.0135, 0), (.0135, .0006)], 20, LENS), c + x * s * .0325 - ax * .0395, x, -w, -ax)); it.append(rigid(turned([(.0168, 0), (.0168, .004), (.0135, .0045)], 20, RUBBER), c + x * s * .0325 - ax * .0370, x, -w, -ax))
            it.append(rigid(turned([(.0062, 0), (.0062, .010), (.005, .011)], 12, POLY), c + x * s * .0325 + w * .016 + ax * .000, x, ax, w))
        k.add('nvg', it, 'nvg')
def build(q=1.):
    quality(q); k = getattr(build, 'k', None) or Head(); build.k = k; k.parts = []; k.helmet(); k.glasses(); k.goggles(); k.goggles(True); k.nvg(); return k
def face(k, i=None, tones=((.60, .37, .26), (.22, .115, .070), (.55, .33, .22), (.52, .33, .20))):
    V = k.V if i is None else k.M[i]; u = np.unique(F_[HF]); re = -np.ones(len(V), int); re[u] = np.arange(len(u)); e = [np.unique(F_[G_ == f'helper-{s}-eye']) for s in 'lr']; it = [(V[u], re[F_[HF]], tones[i or 0], dict(rough=.5))]
    for c in e: q = eye(V[c].mean(0) + [0, 0, .0004]); it.append((q['V'], q['F'], (.75, .73, .70), dict(rough=.1)))
    return it
if __name__ == '__main__':
    import look, kit, time; k = build(float(sys.argv[1]) if len(sys.argv) > 1 else 1.); kit.COL[GLOW] = (.3, .5, .3)
    def sc(gr): 
        o, tr = [], 0
        for a in k.parts:
            if a['group'] in gr: p = a['p']; o.append((p['V'], p['F'], (.5,) * 3, dict(colors=np.array([kit.COL[m] for m in p['mat']]), rough=.75))); tr += sum(1 if f[2] == f[3] else 2 for f in p['F'])
        return o, tr
    print({a['name']: len(a['p']['F']) for a in k.parts}); ims = []; from PIL import Image
    for i, (m, gr, az) in enumerate(((0, (), 25), (1, (), -25), (2, (), 60), (3, (), 5), (0, ('helmet', 'glasses'), 25), (2, ('helmet', 'gogup', 'glasses'), -40), (1, ('helmet', 'goggles', 'nvg'), 15), (3, ('helmet', 'gogup'), 150))): o, tr = sc(gr); look.shoot(f'/tmp/pt/hd{i}.jpg', o + face(k, m), [((0, 1.68, .05), az, 4, .85)], res=520, samples=20, ratio=1.1, lens=70); ims.append(Image.open(f'/tmp/pt/hd{i}.jpg')); print(gr, tr)
    w, h = ims[0].size; sh = Image.new('RGB', (w * 4, h * 2)); [sh.paste(a, ((i % 4) * w, (i // 4) * h)) for i, a in enumerate(ims)]; sh.save('/tmp/pt/head.jpg', quality=90)
