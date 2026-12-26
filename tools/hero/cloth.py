"""Shirt and trousers: cut longer and wider than the man, put on him while he stands straight, and then he takes up his stance (elbows bent, knees soft)
and the cloth has to find out where to go. Those are the folds he keeps. Straightened out again for the game, which bends him back.
usage: cloth.py [2|3: how fine] [frames]      -> suit.npz, suit.jpg"""
import sys, time, ctypes, os; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
STANCE = {}
for s, x in (('L', 1), ('R', -1)): STANCE.update({'ua' + s: [.30 * x, -.86, .40], 'fa' + s: [-.16 * x, -.10, .98], 'th' + s: [.13 * x, -.94, .31], 'sh' + s: [.05 * x, -.95, -.30]})
REST = {}
for s in 'LR':
    for a, b in (('ua', 'fa'), ('fa', 'hd'), ('th', 'sh'), ('sh', 'ft')): REST[a + s] = nz(PIV[ix[b + s]] - PIV[ix[a + s]])
def stance(u): return fk({k: nz(np.array(REST[k]) * (1 - u) + np.array(STANCE[k]) * u) for k in STANCE})
def mats(R, P):
    R, P, piv = helpers(R, P); return np.concatenate([R, (P - np.einsum('jkl,jl->jk', R, piv))[..., None]], -1).astype(np.float32)
def along(V, w):
    """how far down an arm or a leg a point sits (0 at the top, 1 at the cuff), which way that is there, and which limb"""
    out = []
    for s in 'LR':
        for limb, js in (('arm', ('ua', 'fa', 'hd')), ('leg', ('th', 'sh', 'ft'))):
            a, b, c = [PIV[ix[j + s]] for j in js]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); d1, d2 = nz(b - a), nz(c - b); t1 = (V - a) @ d1; t2 = (V - b) @ d2; low = ss(-.05, .05, t2); t = np.where(t2 > 0, l1 + t2, np.minimum(t1, l1)); n = [ix[j + s] for j in (('ua', 'fa', 'tw', 'hd') if limb == 'arm' else ('th', 'sh', 'ft', 'to'))]; m = w[:, n].sum(1); out.append((limb + s, m, np.clip(t / (l1 + l2), 0, 1.1), d1 * (1 - low[:, None]) + d2 * low[:, None], l1 + l2))
    return out
def tights():
    V0, F, G, w = body['V0'], body['F'], body['G'], body['W']; f = F[G == 'helper-tights']; f = f[V0[f][:, :, 1].min(1) > .125]; u = np.unique(f); re = -np.ones(len(V0), int); re[u] = np.arange(len(u)); return V0[u].copy(), re[f], w[u]
def cc(V, F, X, n):
    """rounder: Catmull-Clark, carrying whatever belongs to the points along"""
    import bpy, look
    bpy.ops.wm.read_factory_settings(use_empty=True); o = look.mesh('s', V, F); me = o.data
    for j in range(X.shape[1]): a = me.attributes.new('w%d' % j, 'FLOAT', 'POINT'); a.data.foreach_set('value', X[:, j].astype(np.float32))
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); Y = np.zeros((len(P), X.shape[1]))
    for j in range(X.shape[1]): c = np.empty(len(P), np.float32); me.attributes['w%d' % j].data.foreach_get('value', c); Y[:, j] = c
    q = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', q); return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype(float), q.reshape(-1, 4), Y
def field(V, F, name, h=.006, pad=.09, box=None):
    """distance to the skin of the man standing straight, on a grid"""
    f = f'{W}/{name}.npz'
    if os.path.exists(f): z = np.load(f); return z['G'], z['o'], float(z['h'])
    from scipy.spatial import cKDTree
    n = normals(V, F); T_ = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); r = np.random.default_rng(1); a = np.linalg.norm(np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]), axis=1); t = r.choice(len(T_), 420000, p=a / a.sum()); u = r.random((len(t), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); b = np.c_[1 - u.sum(1), u]; P = (V[T_[t]] * b[..., None]).sum(1); N = nz((n[T_[t]] * b[..., None]).sum(1)); K = cKDTree(P); lo, hi = (V.min(0) - pad, V.max(0) + pad) if box is None else np.array(box, float); g = [np.arange(l, m, h) for l, m in zip(lo, hi)]; Q = np.stack(np.meshgrid(*g, indexing='ij'), -1); s = Q.shape[:3]; d, i = K.query(Q.reshape(-1, 3), k=3, workers=2); e = ((Q.reshape(-1, 1, 3) - P[i]) * N[i]).sum(-1).mean(1); D = (d[:, 0] * np.where(e < 0, -1, 1)).reshape(s).astype(np.float32); near = np.abs(D) < h * 1.5; D[near] = e.reshape(s)[near]
    np.savez(f, G=D, o=lo, h=h); return D, lo, h
def top4(w):
    i = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, i, 1); return i.astype(np.int32), (v / v.sum(1, keepdims=True)).astype(np.float32)
def threads(F, V):
    """edges, diagonals, and across every point from one side to the other"""
    F = np.asarray(F); q = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); q.sort(1); E = np.unique(q, axis=0); Dg = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]]); share = set(map(tuple, np.sort(Dg, 1).tolist())); nb = [[] for _ in range(len(V))]
    for a, b in E.tolist(): nb[a].append(b); nb[b].append(a)
    Bn = []; 
    for v, l in enumerate(nb):
        if len(l) != 4: continue
        for i in range(4):
            for j in range(i + 1, 4):
                a, b = l[i], l[j]
                if ((a, b) if a < b else (b, a)) not in share: Bn.append((a, b, v))
    Bn = np.array(Bn); sk = -np.ones((len(V), 8), np.int32); c = np.zeros(len(V), int)
    for a, b in np.concatenate([E, Dg]).tolist():
        if c[a] < 8: sk[a, c[a]] = b; c[a] += 1
        if c[b] < 8: sk[b, c[b]] = a; c[b] += 1
    return E, Dg, Bn, sk
def cut(V, w):
    """how loose, how much too long, where it is held, and where something is strapped over it"""
    A = along(V, w); y = V[:, 1]; n_ = len(V); ease = np.full(n_, .012); extra = np.zeros_like(V); arm = np.zeros(n_); leg = np.zeros(n_); cuff = np.zeros(n_); hem = np.zeros(n_); dmax = np.full(n_, 9.)
    for n, m, t, d, L in A:
        if n[:3] == 'arm':
            arm = np.maximum(arm, m); e = np.interp(t, [0, .2, .45, .55, .80, .95, 1.0], [.012, .017, .021, .022, .019, .010, .004]); extra += (d * np.interp(t, [0, .15, .85, 1.1], [0, .05, .85, 1])[:, None] * L * EXA) * m[:, None]; cuff = np.maximum(cuff, m * ss(.93, .985, t))
            if n[-1] == 'L': dmax = np.where((m > .7) & (np.abs(t - .235) < .030), .0085, dmax)          # the band with his side's name
        else:
            leg = np.maximum(leg, m); e = np.interp(t, [0, .15, .45, .55, .75, .88, .97], [.012, .020, .023, .024, .024, .022, .010]); extra += (d * np.interp(t, [0, .10, .9, 1.1], [0, .06, .92, 1])[:, None] * L * EXL) * m[:, None]; hem = np.maximum(hem, m * ss(.905, .955, t))
            for t0, wd, dd in ((.418, .013, .0085), (.590, .013, .0085)) + (((.150, .014, .010), (.262, .014, .010)) if n[-1] == 'R' else ()): dmax = np.where((m > .7) & (np.abs(t - t0) < wd / L), dd, dmax)          # knee pads, and the holster
        ease = np.where(m > .5, e, ease * (1 - m) + e * m)
    seat = np.exp(-((y - .90) / .10) ** 2) * ss(.02, -.06, V[:, 2]); ease += .008 * seat; tor = 1 - np.clip(arm + leg, 0, 1); collar = ss(1.505, 1.555, y) * (np.abs(V[:, 0]) < .13); belt = np.exp(-((y - .985) / .024) ** 2) * (1 - np.clip(arm, 0, 1)); vest = tor * ss(1.09, 1.15, y) * ss(1.45, 1.40, y) * ss(.185, .150, np.abs(V[:, 0])); strap = np.clip(1 - np.abs(np.abs(V[:, 0]) - .095) / .045, 0, 1) * ss(1.38, 1.42, y) * tor
    dmax = np.where(vest > .5, np.minimum(dmax, .009), dmax); dmax = np.where((belt > .6), np.minimum(dmax, .009), dmax); dmax = np.where(strap > .5, np.minimum(dmax, .010), dmax)
    pin = np.clip(np.maximum.reduce([ss(.3, .9, collar), cuff, hem, .30 * belt]), 0, 1); return ease * (1 - .75 * collar) * (1 - .3 * belt), extra, pin, dmax, dict(arm=arm, leg=leg, vest=vest, belt=belt, collar=collar, cuff=cuff, hem=hem)
def hang(X, F, Vr, tgt, pin, w, Ms, dmax, slide, ns=14, bend=2e-5, press=6e-7, she=2.5e-7, dmin=.0045, damp=.996, mu=.45, thick=.95, every=3, still=0):
    """Vr: what the threads measure. tgt: where held things belong. Ms: his bones, frame by frame"""
    L = ctypes.CDLL(W + '/hang.so'); E, Dg, Bn, sk = threads(F, Vr); l = lambda e: np.linalg.norm(Vr[e[:, 0]] - Vr[e[:, 1]], axis=1); le = l(E); lb = np.linalg.norm(Vr[Bn[:, 0]] - Vr[Bn[:, 2]], axis=1) + np.linalg.norm(Vr[Bn[:, 1]] - Vr[Bn[:, 2]], axis=1)
    ee = np.concatenate([E, Dg, Bn[:, :2]]).astype(np.int32); ll = np.concatenate([le, l(Dg), lb]).astype(np.float32); c = np.concatenate([np.full(len(E), 2e-9), np.full(len(Dg), she), np.full(len(Bn), 1e-3)]).astype(np.float32); cc_ = np.concatenate([np.full(len(E), press), np.full(len(Dg), she * 3), np.full(len(Bn), bend)]).astype(np.float32); o = np.random.default_rng(2).permutation(len(ee) // 64 + 1); o = (o[:, None] * 64 + np.arange(64)).ravel(); o = o[o < len(ee)]; key = np.argsort(np.minimum(ee[:, 0], ee[:, 1]), kind='stable'); o = key[o]; ee, ll, c, cc_ = ee[o].copy(), ll[o].copy(), c[o].copy(), cc_[o].copy()
    x = X.astype(np.float32).copy(); wi, wv = top4(w); G_, o_, h_ = SKIN; G_ = np.ascontiguousarray(G_, np.float32); fp = lambda a: np.ascontiguousarray(a, np.float32).ctypes.data_as(ctypes.c_void_p); ip = lambda a: np.ascontiguousarray(a, np.int32).ctypes.data_as(ctypes.c_void_p); keep = [np.ascontiguousarray(a, np.float32) for a in (ll, c, cc_, Ms, wv, pin, tgt, Vr, np.full(len(x), dmin) if np.isscalar(dmin) else dmin, dmax, np.ones(len(x)))]; ki = [np.ascontiguousarray(a, np.int32) for a in (ee, wi, sk)]
    P = lambda a: a.ctypes.data_as(ctypes.c_void_p); F_ = ctypes.c_float; L.grid(P(G_), *G_.shape, F_(o_[0]), F_(o_[1]), F_(o_[2]), F_(h_)); th = float(np.mean(le)) * thick
    L.hang(len(x), P(x), len(ee), P(ki[0]), P(keep[0]), P(keep[1]), P(keep[2]), len(Ms), Ms.shape[1], P(keep[3]), P(ki[1]), P(keep[4]), P(keep[5]), P(keep[6]), P(keep[7]), slide, P(keep[8]), P(keep[9]), F_(th), ns, F_(9.8), F_(damp), F_(mu), every, P(ki[2]), 8, P(keep[10])); return x.astype(float)
EXA, EXL = float(os.environ.get('EXA', .10)), float(os.environ.get('EXL', .085)); BF = body['F'][body['G'] == 'body']; SKIN = None
def shots(path, X, F, close=False): import look; look.shoot(path, [(X, F, (.40, .41, .37))], [((.24, 1.30, .18), 62, 8, .95), ((.10, .92, .10), 15, 5, 1.0), ((-.10, .62, .05), -28, 5, 1.0), ((.16, .36, .0), 120, 8, .9)] if close else [((0, .95, .05), 25, 6, 3.3), ((0, .95, .05), -150, 6, 3.3), ((0, 1.28, .1), 75, 10, 1.5), ((0, .45, .05), 60, 5, 1.6)], res=640, samples=10, cols=4)
env = lambda k, d: type(d)(os.environ.get(k, d))
if __name__ == '__main__':
    t0 = time.time(); BV = body['V']; SKIN = field(BV, BF, 'skin'); out = env('OUT', 'suit'); step = sys.argv[1]
    if step == 'one':                                                        # big folds, and all of the movement
        fr = 200; V, F, w = tights(); V, F, w = cc(V, F, w, 2); w = np.maximum(w, 0); w /= w.sum(1, keepdims=True); N = normals(V, F); ease, extra, pin, dmax, M = cut(V, w); w36 = split(w); tgt = V + N * (ease * .45)[:, None]; Vr = V + N * (ease * env('EASE', .8))[:, None] + extra; g = np.random.default_rng(3); r_ = sum(np.sin(V @ g.normal(size=3) * f + g.random() * 6) for f in (60, 75, 90, 110, 130, 160)) / 6
        Ms = np.array([mats(*stance(0 if f < 25 else float(ss(25, 115, f)))) for f in range(fr)]); X0 = Vr + N * (r_ * .0015)[:, None]; m0 = Ms[0]; X0 = np.einsum('ij,jkl,il->ik', w36, m0[..., :3], X0) + w36 @ m0[..., 3]
        X = hang(X0, F, Vr, tgt, pin, w36, Ms, dmax, 25, bend=env('BEND', 4e-6), press=env('PRESS', 6e-7), damp=env('DAMP', .996), ns=env('NS', 30), she=env('SHE', 1e-7)); np.savez(f'{W}/{out}1.npz', P=X, F=F, w=w, V=V, Vr=Vr, tgt=tgt, pin=pin, dmax=dmax, **{'m_' + k: v for k, v in M.items()}); shots(f'{W}/{out}1.jpg', X, F)
    else:                                                                    # and the small ones in between: the same threads, twice as many
        z = np.load(f'{W}/{env("IN", "suit")}1.npz'); ks = ['w', 'V', 'Vr', 'tgt', 'pin', 'dmax'] + [k for k in z.files if k[:2] == 'm_']; A = [z[k].reshape(len(z['P']), -1) for k in ks]; X, F, Y = cc(z['P'], z['F'], np.concatenate(A, 1), 1); o, i = {}, 0
        for k, a in zip(ks, A): o[k] = Y[:, i:i + a.shape[1]]; i += a.shape[1]
        w = np.maximum(o['w'], 0); w /= w.sum(1, keepdims=True); w36 = split(w); pin = np.clip(o['pin'][:, 0], 0, 1); dmax = np.where(o['dmax'][:, 0] > 1, 9., o['dmax'][:, 0]); g = np.random.default_rng(4); N = normals(X, F); r_ = sum(np.sin(o['V'] @ g.normal(size=3) * f + g.random() * 6) for f in (190, 230, 280, 340)) / 4; X = X + N * (r_ * .0010 * (1 - pin))[:, None]; Vr = o['Vr'] + (o['Vr'] - o['V']) * env('MORE', .15)
        fr = env('FR', 60); X = hang(X, F, Vr, o['tgt'], pin, w36, np.repeat(mats(*stance(1))[None], fr, 0), dmax, 0, bend=env('BEND', 3e-6), press=env('PRESS', 2e-7), damp=env('DAMP', .992), ns=env('NS', 30), she=env('SHE', 1e-7), every=4); np.savez(f'{W}/{out}2.npz', P=X, F=F, w=w, V=o['V'], Vr=o['Vr'], pin=pin, dmax=dmax, **{k: o[k][:, 0] for k in o if k[:2] == 'm_'}); shots(f'{W}/{out}2.jpg', X, F); shots(f'{W}/{out}2c.jpg', X, F, True)
    print(step, 'done', len(X), round(time.time() - t0), 's')
