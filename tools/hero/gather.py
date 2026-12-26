"""Everything he is and everything he may wear in one heap: points with their stuff, bones, wear and shade, and which group each belongs to.
Triangles nobody can ever see are left out.       -> man.npz (all but the uniform), suit.npz -> cloth.npz (the uniform, fine)       usage: gather.py"""
import sys, bpy, os, json, ctypes, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import shapes as SH, kit as KT, head as HD, soft as SF, figure as FG
GROUPS = ['body', 'helmet', 'glasses', 'goggles', 'gogup', 'nvg', 'pack', 'gaiter_dn', 'gaiter_up', 'head0', 'head1', 'head2', 'head3']; GI = {g: i for i, g in enumerate(GROUPS)}
FING = ['t1', 't2', 't3', 'i1', 'i2', 'i3', 'm1', 'm2', 'm3', 'r1', 'r2', 'r3', 'p1', 'p2', 'p3']       # bones 36.. (right hand), 51.. (left hand)
def tris(F, V):
    """quads into triangles, across the shorter way"""
    F = np.asarray(F); t = F[:, 2] == F[:, 3]; T3 = F[t][:, :3]; q = F[~t]
    if len(q): d = np.linalg.norm(V[q[:, 0]] - V[q[:, 2]], axis=1) <= np.linalg.norm(V[q[:, 1]] - V[q[:, 3]], axis=1); T3 = np.concatenate([T3, q[d][:, [0, 1, 2]], q[d][:, [0, 2, 3]], q[~d][:, [0, 1, 3]], q[~d][:, [1, 2, 3]]])
    return T3[(T3[:, 0] != T3[:, 1]) & (T3[:, 1] != T3[:, 2]) & (T3[:, 0] != T3[:, 2])]
def tnormals(V, T_, key=None):
    """angle-weighted; points at the same place share theirs if key says so"""
    e = V[T_]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(l, 1e-14); k = np.arange(len(V)) if key is None else key; o = np.zeros((k.max() + 1, 3))
    for c in range(3): a, b = nz(e[:, (c + 1) % 3] - e[:, c]), nz(e[:, (c + 2) % 3] - e[:, c]); np.add.at(o, k[T_[:, c]], n * np.arccos(np.clip((a * b).sum(1), -1, 1))[:, None])
    return nz(o)[k]
LIB = ctypes.CDLL(W + '/ao.so')
def sky(P, N, T3, rays=96, far=.35, lift=.0012):
    """how much of the open each point sees, as far as `far`"""
    f = lambda a: np.ascontiguousarray(a, np.float32); P, N, T3 = f(P), f(N), f(T3).reshape(-1, 9); o = np.zeros(len(P), np.float32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); LIB.ao(len(P), p(P), p(N), len(T3), p(T3), rays, ctypes.c_float(far), ctypes.c_float(lift), p(o)); return o
def wide(V, T_, x, r, up=True):
    """the most (or least) of x anywhere within r"""
    from scipy.spatial import cKDTree
    K = cKDTree(V); s = max(1, len(V) // 60000); q = K.query(V, k=1)[1]; o = x.copy()
    from scipy.sparse import csr_matrix
    E = np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]); L = np.median(np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)); n = max(1, int(np.ceil(r / max(L, .0008))))
    for _ in range(min(n, 40)):
        p = o.copy()
        for a, b in ((0, 1), (1, 0)): np.maximum.at(p, E[:, a], o[E[:, b]]) if up else np.minimum.at(p, E[:, a], o[E[:, b]])
        o = p
    return o
def press(R, F, parts, reach=.032, gap=.0012, thick=.0034):
    """what is strapped on holds the cloth down: wherever a point of it would stand out through a strap or a pouch, it goes in under it, and its neighbours with it"""
    from mathutils import Vector
    from scipy.sparse import csr_matrix
    FT = tris(F, R); N = tnormals(R, FT); E = np.concatenate([FT[:, [0, 1]], FT[:, [1, 2]], FT[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); A = csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(R),) * 2); A.data[:] = 1; dg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    for _ in range(12): N = nz(.5 * N + .5 * (A @ N) / dg[:, None])
    V = np.concatenate([p['V'] for p in parts]); o = np.cumsum([0] + [len(p['V']) for p in parts]); T_ = np.concatenate([tris(p['F'], p['V']) + a for p, a in zip(parts, o)]); from scipy.spatial import cKDTree; near = np.nonzero(cKDTree(V).query(R, k=1)[0] < .055)[0]; from mathutils.bvhtree import BVHTree; b = BVHTree.FromPolygons(V.tolist(), T_.tolist()); d = np.zeros(len(R))
    for i in near:
        # from the outside in: the first strap a point meets that lies under it, or just over it, is the one that holds it
        n = Vector(N[i]); q = Vector(R[i]) + n * .004; h = b.ray_cast(q, -n, reach)
        if h[0] is not None and h[1].dot(n) > .25: d[i] = min(0, .004 - h[3] - thick - gap)
    d = np.maximum(d, -.034); m = d.copy()
    for _ in range(3): l = -(A.multiply((-d)[None, :])).max(1).toarray().ravel(); d = np.minimum(d, l * .8)
    for _ in range(6): d = np.minimum(m, .4 * d + .6 * (A @ d) / dg)
    print('pressed', int((m < 0).sum()), 'points, up to', round(-m.min() * 1000, 1), 'mm; half of them more than', round(-np.median(m[m < 0]) * 1000, 1)); return R + N * d[:, None]
if __name__ == '__main__':
    t0 = time.time(); k = KT.build(1.); h = HD.build(1.); so = SF.build(1.); P_ = []
    def add(group, V, T_, uv, mat, wear, w, N=None, key=None):
        N = tnormals(V, T_, key) if N is None else N; P_.append(dict(g=GI[group], V=V, T=T_, uv=uv, mat=np.broadcast_to(mat, len(V)).astype(np.uint8), wear=np.broadcast_to(wear, len(V)).astype(np.float32), w=w, N=N))
    f36 = lambda w: np.c_[split(w), np.zeros((len(w), 30))]
    for a in k.parts + h.parts + so:
        p = a['p']; g = {'goggles_up': 'gogup'}.get(a['group'], a['group']); add(g, p['V'], tris(p['F'], p['V']), p['uv'], p['mat'], p['wear'], f36(a['W']))
    # four heads: MakeHuman's own unwrapping, so points on a seam are there twice
    hu = np.load(W + '/head_uv.npz'); vt, FF, FU = hu['U'], hu['FF'], hu['FU']; key, inv = np.unique(np.stack([FF.ravel(), FU.ravel()], 1), axis=0, return_inverse=True); inv = inv.reshape(-1, 4)
    for i in range(4):
        V = k_ = h.M[i][key[:, 0]]; w = HD.Head.neck(None, V); _, kk = np.unique(key[:, 0], return_inverse=True); add(f'head{i}', V, tris(inv, V), (vt[key[:, 1]] + [i % 2, i // 2]) / 2, SKIN, 0, f36(w), key=kk)
        for s in 'lr': c = h.M[i][np.unique(HD.F_[HD.G_ == f'helper-{s}-eye'])].mean(0); q = HD.eye(c); w = np.zeros((len(q['V']), 24)); w[:, ix['head']] = 1; add(f'head{i}', q['V'], tris(q['F'], q['V']), q['uv'], EYE, 0, f36(w))
    # gloves, on the straight arm; their fingers have bones of their own
    for s in 'RL':
        V, F, w, Rf, o, m, uv = FG.glove(s); X = (V * [m, 1, 1]) @ Rf.T + o; F = F[:, ::-1] if m < 0 else F; W3 = np.zeros((len(V), 66)); tw = w[:, :3].sum(1); hd = w[:, 3]; a = np.zeros((len(V), 24)); a[:, ix['tw' + s]] = tw; a[:, ix['hd' + s]] = hd + w[:, 4:].sum(1); a = split(a); fg = w[:, 4:].sum(1); a[:, ix['hd' + s]] = np.maximum(a[:, ix['hd' + s]] - fg, 0); W3[:, :36] = a; W3[:, (36 if s == 'R' else 51):(51 if s == 'R' else 66)] = w[:, 4:]; _, kk = np.unique(np.round(X, 6), axis=0, return_inverse=True); gr = np.load(W + '/glove_rect.npy'); add('body', X, F, gr[:2] + uv * gr[2], GLOVE, 0, W3 / W3.sum(1, keepdims=True), key=kk.ravel())
    # the uniform, fine, with its pattern
    z = np.load(W + '/suit2.npz'); R = press(np.load(W + '/rest.npz')['P'], z['F'], [a['p'] for a in k.parts if a['name'] in ('belt', 'band', 'kneeL', 'kneeR', 'holster', 'sideL', 'sideR', 'cargoL', 'cargoR', 'sleeveL', 'sleeveR', 'strapL', 'strapR')]); pt = np.load(W + '/pattern.npz'); F = z['F']; uv = np.round(pt['uv'].reshape(-1, 2), 6); kc = np.unique(np.c_[F.ravel(), uv], axis=0, return_inverse=True); ky, inv = kc[0], kc[1].reshape(-1, 4); src = ky[:, 0].astype(int); V = R[src]; ST = tris(inv, V); N0 = tnormals(R, tris(F, R)); suit = dict(V=V, T=ST, uv=ky[:, 1:], src=src, N=N0[src]); print('gathered', sum(len(p['T']) for p in P_), 'triangles without the uniform,', len(ST), 'with it;', round(time.time() - t0), 's')
    # shade: against himself as he is dressed most of the time, plus the thing itself
    tri = lambda ps: np.concatenate([p['V'][p['T']] for p in ps]); base = [p for p in P_ if p['g'] in (0, 1, 9)]; S3 = R[tris(z['F'], R)]; B3 = np.concatenate([tri(base), S3])
    for g in range(len(GROUPS)):
        ps = [p for p in P_ if p['g'] == g]
        if not ps: continue
        sc = B3 if g in (0, 1) else np.concatenate([tri([p for p in base if p['g'] != 9] + ps), S3]) if g >= 9 else np.concatenate([B3, tri(ps)])
        V, N = np.concatenate([p['V'] for p in ps]), np.concatenate([p['N'] for p in ps]); a = sky(V, N, sc); o = sky(V, N, sc if g < 9 else np.concatenate([tri(ps)]), 160, 4., .0008) if g != 0 else sky(V, N, np.concatenate([tri([p for p in base if p['g'] != 9]), S3]), 160, 4., .0008); i = 0
        for p in ps: n = len(p['V']); p['ao'] = a[i:i + n]; p['see'] = o[i:i + n]; i += n
    u = np.unique(z['F']); suit['ao'] = sky(R, N0, B3, 96)[src]; see = sky(R, N0, np.concatenate([tri([p for p in base if p['g'] != 9]), S3]), 160, 4., .0008); print('shade', round(time.time() - t0), 's')
    # what nobody sees goes, with a hand's breadth to spare for when he bends
    FT = tris(z['F'], R); w_ = wide(R, FT, see, .022); keep = (w_[src][ST] > .006).any(1); suit['T'] = ST[keep]; print('uniform: seen', round(keep.mean(), 3)); n0 = n1 = 0
    for p in P_:
        _, kk = np.unique(np.round(p['V'], 5), axis=0, return_inverse=True); kk = kk.ravel(); s = np.zeros(kk.max() + 1); np.maximum.at(s, kk, p['see']); s = wide(p['V'], p['T'], s[kk], .004); q = (s[p['T']] > .004).any(1); n0 += len(q); n1 += q.sum(); p['T'] = p['T'][q]
    print('the rest: seen', round(n1 / n0, 3), n1); i = 0; T3 = []
    for p in P_: T3.append(p['T'] + i); i += len(p['V'])
    c = lambda f: np.concatenate([p[f] for p in P_]); J = c('w'); order = np.argsort(-J, 1)[:, :4]; Wt = np.take_along_axis(J, order, 1); Wt /= Wt.sum(1, keepdims=True)
    np.savez(W + '/man.npz', V=c('V'), N=c('N'), T=np.concatenate(T3), uv=c('uv'), mat=c('mat'), wear=c('wear'), ao=c('ao'), J=order, Wt=Wt, g=np.concatenate([np.full(len(p['V']), p['g']) for p in P_])); suit['V0'] = z['V'][src]; suit['pin'] = z['pin'][src]; w6 = split(z['w'])[src]; suit['J'] = np.argsort(-w6, 1)[:, :4]; q = np.take_along_axis(w6, suit['J'], 1); suit['Wt'] = q / q.sum(1, keepdims=True); suit['panel'] = np.zeros(len(src), int); suit['panel'][inv.ravel()] = np.repeat(pt['panel'], 4); np.savez(W + '/cloth.npz', k=pt['k'], R=R, **suit); print('done', round(time.time() - t0), 's')
