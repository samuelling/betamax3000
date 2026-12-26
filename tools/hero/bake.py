"""The uniform for the game: few triangles for its shape, and one picture for all of its folds, seams and stitches (red and green: which way the cloth faces; blue: shade;
alpha: how worn or dirty). The gloves lie in a corner of the same picture.        -> suit_lods.npz, man_n.png      usage: bake.py"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import subprocess, json, ctypes, time, cv2; from common import *
from scipy.sparse import csr_matrix; from scipy.ndimage import gaussian_filter, distance_transform_edt
N_ = 2048; ROOT = '/home/claude/betamax3000/'; RA = ctypes.CDLL(W + '/raster.so'); KN = 1.2
def thin(P, I, steps, A=None, wA=None, lock=None, chain=True):
    """steps: [triangles, error in metres, flags]"""
    d = '/tmp/pt/thin'; f32 = lambda a: np.ascontiguousarray(a, np.float32); f32(P).tofile(d + '.P'); np.ascontiguousarray(I, np.uint32).tofile(d + '.I'); ext = float(np.ptp(P, axis=0).max()); j = dict(P=d + '.P', I=d + '.I', out=d + '.o', chain=chain, steps=[[int(n), float(e), ['ErrorAbsolute', *fl]] for n, e, *fl in steps])
    if A is not None: f32(A).tofile(d + '.A'); j.update(A=d + '.A', na=A.shape[1], w=[float(x) / ext for x in wA])
    if lock is not None: np.ascontiguousarray(lock, np.uint8).tofile(d + '.L'); j['L'] = d + '.L'
    json.dump(j, open(d + '.json', 'w')); print('   thinned to', subprocess.run(['node', 'tools/hero/thin.mjs', d + '.json'], capture_output=True, text=True, cwd=ROOT).stdout.strip()); return [np.fromfile(f'{d}.o.{i}', np.uint32).reshape(-1, 3).astype(int) for i in range(len(steps))]
def raster(uv, T_, n=N_, slack=1.6):
    q = np.ascontiguousarray((uv[T_] * n).reshape(-1, 6), np.float32); i = np.full(n * n, -1, np.int32); b = np.zeros((n * n, 2), np.float32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); RA.raster(len(T_), p(q), n, p(i), p(b), ctypes.c_float(slack)); return i, np.c_[1 - b.sum(1), b]
def spread(T_, n):
    E = np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); A = csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]; return lambda x, k, a=.5: [x := (1 - a) * x + a * (A @ x) / d for _ in range(k)][-1]
BENT = ['kneel_aim@1/0', 'sprint@0.2/0', 'sit@0.5/0']
def bent(V, J, Wt):
    """the same points on a man who kneels, runs, sits: a straight arm needs no rings at the elbow until it bends"""
    J = np.where(J > 50, ix['hdL'], np.where(J > 35, ix['hdR'], J)); w = np.zeros((len(V), 36)); [np.add.at(w, (np.arange(len(V)), J[:, c]), Wt[:, c]) for c in range(4)]; return np.concatenate([skin(V, w, *pose_of(n)) for n in BENT], 1)
SUIT = [17000, 7200, 2600, 900, 280]
def frames(V, N, uv, T_, i, b):
    """what the shader makes of each pixel: its normal, and which way u and v grow (nrmap in src/gl.js)"""
    t = T_[i]; n = nz((N[t] * b[..., None]).sum(1)); e1, e2 = V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]; u1, u2 = uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]; flip = np.sign((np.cross(e1, e2) * n).sum(1, keepdims=True)); p2, p1 = np.cross(e2, n) * flip, np.cross(n, e1) * flip; a = p2 * u1[:, :1] + p1 * u2[:, :1]; c = p2 * u1[:, 1:] + p1 * u2[:, 1:]; s = 1 / np.sqrt(np.maximum(np.maximum((a * a).sum(1), (c * c).sum(1)), 1e-30))[:, None]; return n, a * s, c * s
def encode(n, a, c, want):
    """want: how it should face. -> red, green"""
    k = np.maximum((want * n).sum(1), .12)[:, None]; p = want / k; p = p - n * (p * n).sum(1, keepdims=True); aa, cc, ac = (a * a).sum(1), (c * c).sum(1), (a * c).sum(1); pa, pc = (p * a).sum(1), (p * c).sum(1); D = np.maximum(aa * cc - ac * ac, 1e-9); x, y = (pa * cc - pc * ac) / D, (pc * aa - pa * ac) / D; y = -y; r2 = x * x + y * y; k = np.sqrt(1 / (1 + r2)); return np.clip(np.c_[x * k, y * k] / KN * .5 + .5, 0, 1)
if __name__ == '__main__':
    t0 = time.time(); z = dict(np.load(W + '/cloth.npz')); V, T_, uv, src, k = z['V'], z['T'], z['uv'], z['src'], float(z['k']); R = z.pop('R'); nR = len(R); FT = src[T_]; sp = spread(FT, nR); N0 = np.zeros((nR, 3)); N0[src] = z['N']; Ns = nz(sp(N0, 90)); Ns = Ns[src]; L = thin(V, T_, [(s, e) for s, e in zip(SUIT, (.004, .010, .022, .05, .12))], np.c_[uv * k, bent(V, z['J'], z['Wt']), Ns], [.18] * 2 + [.6] * 9 + [.004] * 3); np.savez(W + '/suit_lods.npz', N=Ns, **{f'L{i}': l for i, l in enumerate(L)}); print('thinned', round(time.time() - t0), 's')
    # every pixel of the picture: what the coarse shape does there, what the fine cloth does there
    i0, b0 = raster(uv, L[0]); i1, b1 = raster(uv, z['T']); on = (i0 >= 0) & (i1 >= 0); ix_ = np.nonzero(on)[0]; print('covered', round(on.mean(), 3)); i0, b0, i1, b1 = i0[ix_], b0[ix_], i1[ix_], b1[ix_]; t1 = T_[i1]; at_ = lambda x: (x[t1] * (b1[..., None] if x.ndim > 1 else b1)).sum(1); nh = nz(at_(z['N'])); n, a, c = frames(V, Ns, uv, L[0], i0, b0)
    np.savez('/tmp/pt/bake0.npz', ix_=ix_, nh=nh.astype(np.float32), n=n.astype(np.float32), a=a.astype(np.float32), c=c.astype(np.float32), v0=at_(z['V0']).astype(np.float32), ao=at_(z['ao']).astype(np.float32), pin=at_(z['pin']).astype(np.float32), panel=z['panel'][t1[:, 0]].astype(np.int8), Ns=at_(Ns).astype(np.float32), vh=at_(V).astype(np.float32)); print('laid out', round(time.time() - t0), 's'); rg = encode(n, a, c, nh); m = (rg * 2 - 1) * KN; back = nz(a * m[:, :1] - c * m[:, 1:] + n * np.sqrt(np.maximum(.05, 1 - (m * m).sum(1)))[:, None]); d = np.degrees(np.arccos(np.clip((back * nh).sum(1), -1, 1))); print('read back, off by (degrees)', np.percentile(d, [50, 90, 99, 99.9]).round(2), 'coarse against fine', np.percentile(np.degrees(np.arccos(np.clip((n * nh).sum(1), -1, 1))), [50, 90, 99]).round(1))
    # ---------------------------------------------------------------- what is sewn: heights in metres, laid over the folds
    import cloth as CL; from PIL import Image
    Q = np.load('/tmp/pt/bake0.npz'); v0, panel, w0 = Q['v0'].astype(float), Q['panel'], None; st = np.load(W + '/suit2.npz'); w24 = st['w']; A_ = CL.along(st['V'], w24); full = lambda x, bg=0.: (lambda im: (im.__setitem__(ix_, x), im.reshape(N_, N_))[1])(np.full(N_ * N_, bg, np.float32)); px = k / N_; per = lambda x: at_(x[src]).astype(float); g_ = np.random.default_rng(12); noise = lambda f, n=5, s=(1, 1, 1): sum(np.sin(v0 @ (g_.normal(size=3) * f * np.array(s)) + g_.random() * 6.28) for _ in range(n)) / n ** .5
    h = np.zeros(len(ix_)); ft = R; TF = FT
    def slope(f):
        """how fast a value on the points changes, per metre along the cloth"""
        X = st['V']; e1, e2 = X[TF[:, 1]] - X[TF[:, 0]], X[TF[:, 2]] - X[TF[:, 0]]; n_ = np.cross(e1, e2); d = np.maximum((n_ * n_).sum(1, keepdims=True), 1e-18); f1, f2 = f[TF[:, 1]] - f[TF[:, 0]], f[TF[:, 2]] - f[TF[:, 0]]; G = (np.cross(e2, n_) * f1[:, None] + np.cross(n_, e1) * f2[:, None]) / d; l = np.linalg.norm(G, axis=1); o = np.zeros(nR); c = np.zeros(nR); [np.add.at(o, TF[:, j], l) for j in range(3)]; [np.add.at(c, TF[:, j], 1) for j in range(3)]; return sp((o / np.maximum(c, 1))[:, None], 12)[:, 0]
    def iso(f, v): s = np.maximum(slope(f), 1e-3); return per(f - v) / np.maximum(per(s), 1e-3)
    box_ = lambda d, a, b, s=.0011: ss(a - s, a + s, d) * ss(b + s, b - s, d)
    def seam_(d, s, on=1., wd=.0085, hi=.0010, rows=(.0016, .0068)):
        """two layers folded into each other and sewn down twice; d: how far from it, s: how far along it"""
        global h, worn; e = box_(d, 0, wd) * on; o = hi * e
        for r in rows: o = o - .00042 * np.exp(-((d - r) / .0008) ** 2) * (.72 + .28 * np.sin(s * 2 * np.pi / .0034)) * on
        o = o + .0009 * np.exp(-(np.maximum(np.abs(d - wd / 2) - wd / 2, 0) / .009) ** 1.3) * np.sin(s * 2 * np.pi / .017 + 1.7 * np.sin(s * 61) + 1.1 * np.sin(s * 143)) * on * .8; h = h + o; worn = np.maximum(worn, e * .8)
    worn = np.zeros(len(ix_)); y = v0[:, 1]; X_ = v0[:, 0]; tor = panel < 2
    for i, s in enumerate('LR'):
        sg = 1 if s == 'L' else -1; u, l, hh = [PIV[ix[j + s]] for j in ('ua', 'fa', 'hd')]; d1, d2 = nz(l - u), nz(hh - l); kk = ((v0 - l) @ nz(d1 + d2) > 0)[:, None]; d = np.where(kk, d2, d1); r = v0 - l; al = (r * d).sum(1); r = r - al[:, None] * d; up = nz(np.array([0, 1., 0]) - d * d[:, 1:2]); sd = np.cross(d, up); a = np.arctan2((r * sd).sum(1), (r * up).sum(1)); rr = np.linalg.norm(r, axis=1); m = panel == 2 + i; nm, mm, tt, dd, ll = [q for q in A_ if q[0] == 'arm' + s][0]
        seam_((np.pi - np.abs(a)) * rr * np.sign(a) * sg, al, m); seam_(iso(mm, .62), a * .07, m | tor); en = np.linalg.norm(hh - l) - al; seam_(en - .052, a * .045, m, hi=.0012); seam_(en - .012, a * .045, m, wd=.004, rows=(.002,))
        # leather over the elbow, sewn on
        ab = (a * sg + np.pi / 2); ab = np.arctan2(np.sin(ab), np.cos(ab)) * rr; q = np.sqrt((ab / .052) ** 2 + ((al + .005) / .088) ** 2); dq = (1 - q) * .060; h = h + m * (.0011 * ss(0, .0022, dq) - .0004 * np.exp(-((dq - .005) / .0008) ** 2) * (.7 + .3 * np.sin(np.arctan2(ab, al) * 95))); worn = np.maximum(worn, m * np.exp(-((dq - .001) / .003) ** 2) * .6)
        hp, kn, ft_ = [PIV[ix[j + s]] for j in ('th', 'sh', 'ft')]; m = panel == 4 + i; c0 = np.where(y[:, None] > kn[1], hp + (kn - hp) * ((y[:, None] - hp[1]) / (kn[1] - hp[1])), kn + (ft_ - kn) * ((y[:, None] - kn[1]) / (ft_[1] - kn[1]))); r = v0 - c0; a = np.arctan2(-r[:, 2], r[:, 0] * sg); rr = np.linalg.norm(r[:, [0, 2]], axis=1)
        seam_((np.pi - np.abs(a)) * rr * np.sign(a), y, m & (y < .80)); seam_(-a * rr + .002, y, m & (y > .16)); seam_(X_ * sg - .0005, y, m & (y > .80), wd=.010)
        # the way into his front pocket: a slant from the belt to the side seam
        q = (a * rr + .085) * .62 - (y - .955) * .78; h = h + m * (v0[:, 2] > 0) * (y > .83) * (y < .962) * (.0011 * box_(q, 0, .016) - .0004 * (np.exp(-((q - .003) / .0008) ** 2) + np.exp(-((q - .013) / .0008) ** 2))); 
        seam_(np.abs(y - .52) - .066, a * .08, m * (np.abs(a) < 2.2) * (np.cos(a + np.pi / 2) > -.2), wd=.006, rows=(.002,), hi=.0008)          # the knee is cut double
    zb = st['V'][:, 2] - np.interp(st['V'][:, 1], [.95, 1.1, 1.3, 1.42, 1.50, 1.6], [.0, .005, -.005, -.02, -.035, -.03]); seam_(iso(zb, 0), y, tor & (y < 1.46)); seam_(iso(st['V'][:, 1] + .35 * np.abs(st['V'][:, 0]), 1.448), X_, tor & (v0[:, 2] < .0)); seam_(y - (1.512 + .16 * (v0[:, 2] - .02)), np.arctan2(X_, v0[:, 2] - .02) * .07, tor)
    f_ = tor & (v0[:, 2] > .02) & (y > 1.30); h = h + f_ * (.0016 * box_(np.abs(X_), -1, .0045) + .0006 * box_(np.abs(X_), .0045, .016) - .0004 * np.exp(-((np.abs(X_) - .0135) / .0008) ** 2) + .0007 * box_(np.abs(X_), -1, .003) * np.sin(y * 2 * np.pi / .0026))
    # cloth is never quite smooth
    h = h + (noise(130, 6) * .00016 + noise(260, 6) * .00010 + noise(520, 5) * .00005) * (1 - .5 * Q['pin']); H = full(h); H = gaussian_filter(H, .6); M_ = full(np.ones(len(ix_))) > .5; gx, gy = np.zeros_like(H), np.zeros_like(H); gx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) / (2 * px) * (M_[:, 2:] & M_[:, :-2]); gy[1:-1] = (H[2:] - H[:-2]) / (2 * px) * (M_[2:] & M_[:-2]); gx, gy = gx.ravel()[ix_, None], gy.ravel()[ix_, None]; lim = np.maximum(1, np.hypot(gx, gy) / .9)
    n, a, c, nh = [Q[q].astype(float) for q in ('n', 'a', 'c', 'nh')]; want = nz(nh - a * gx / lim - c * gy / lim); rg = encode(n, a, c, want)
    # how it has been worn: paler where it stands out, darker in the folds, dirty at the knees, the elbows and the seat
    Sm = sp(R, 60); dsp = ((R - Sm) * Ns_all).sum(1) if 'Ns_all' in globals() else ((R - Sm) * nz(sp(N0, 60))).sum(1); fold = per(dsp); tone = .5 + .115 * np.tanh(fold / .0028) + .05 * noise(9, 6) + .035 * noise(33, 6) + .022 * noise(120, 5) + .10 * worn * (.6 + .4 * noise(70, 4)) - .11 * np.exp(-((y - .50) / .07) ** 2) * (v0[:, 2] > .02) * (panel > 3) - .06 * ss(.36, .14, y) - .05 * np.exp(-((y - .90) / .07) ** 2) * (v0[:, 2] < 0); tone = tone * (.62 + .38 * np.clip(Q['ao'] * 1.15, 0, 1)); tone = np.clip(tone, .06, .98)
    out = np.zeros((N_ * N_, 3), np.float32); out[:, 0] = out[:, 1] = out[:, 2] = .5; out[ix_] = np.c_[rg, tone]; out = out.reshape(N_, N_, 3); full_ = M_.copy()
    # the gloves: the picture they already have, small, in the largest free corner
    hx, hy, hw, hh = np.load(W + '/pattern.npz')['hand']; mg = 4; c0, r0, e2 = int(np.ceil(hx * N_)) + mg, int(np.ceil(hy * N_)) + mg, int(min(hw, hh) * N_) - 2 * mg - 1; print('gloves', e2, 'at', c0, r0, 'free', not M_[r0:r0 + e2, c0:c0 + e2].any())
    gn, gb = [cv2.imread(ROOT + f'public/a/t/glove_{q}.jpg')[..., ::-1].astype(np.float32) / 255 for q in 'nb']; gn, gb = [cv2.resize(q, (e2, e2), interpolation=cv2.INTER_AREA) for q in (gn, gb)]; lu = (gb ** 2.2) @ np.array([.3, .59, .11], np.float32); lu = lu / np.median(lu); out[r0:r0 + e2, c0:c0 + e2] = np.dstack([gn[..., :2], np.clip(.5 * lu ** .55, .05, .98)]); full_[r0:r0 + e2, c0:c0 + e2] = True
    # colours run on past the edges, so that nothing bleeds in from outside
    nr = distance_transform_edt(~full_, return_indices=True)[1]; out = out[nr[0], nr[1]]; im = np.round(out * 255).astype(np.uint8); Image.fromarray(im).save(W + '/man_n.png'); np.save(W + '/glove_rect.npy', np.array([c0, r0, e2]) / N_); Image.fromarray(im).resize((1024, 1024), Image.LANCZOS).save('/tmp/pt/man_n.jpg', quality=90); print('done', round(time.time() - t0), 's')
