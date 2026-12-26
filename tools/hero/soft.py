"""What is grown from the body itself: neck gaiter (round the neck, or up over the nose), boots, gloves. build(q) -> parts, like kit.py. usage: soft.py [q]"""
import sys, bpy, os, json; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import shapes as SH, cloth as CL, head as HD, look
from scipy.ndimage import gaussian_filter, gaussian_filter1d; from scipy.spatial import cKDTree, ConvexHull; from mathutils import Vector
RIG = json.load(open('/home/claude/betamax3000/public/a/models.json'))['hand']['rig']; HB = RIG['bones']
def gaiter(up):
    """a tube of knitted cloth, twice as long as the neck, pushed down; or pulled up over the nose and hanging loose below"""
    f = f'{W}/gaiter_{"up" if up else "dn"}.npz'
    if os.path.exists(f): z = np.load(f); return z['P'], z['F'], z['U']
    k = HD.Head(); V = k.M.max(0) * 0 + k.V; BV = body['V'].copy(); BV[:len(V)] = np.where((HD.HW > .25)[:, None], V, BV); CL.SKIN = CL.field(BV, CL.BF[BV[CL.BF][:, :, 1].min(1) > 1.38], 'skinhead', h=.004, box=((-.17, 1.42, -.13), (.17, 1.74, .25))); n, m = 128, 90 if up else 84; a = 2 * np.pi * np.arange(n) / n; s = np.linspace(0, 1, m); b = bvh(BV, CL.BF)
    top = np.interp(np.abs(np.degrees(np.arctan2(np.sin(a), np.cos(a)))), [0, 14, 30, 60, 90, 180], [1.679, 1.674, 1.656, 1.642, 1.633, 1.615]) if up else np.full(n, 1.592) - .018 * np.cos(a); bot = 1.478 + .010 * np.cos(a); c = lambda y: np.interp(y, [1.45, 1.52, 1.58, 1.64, 1.68], [.012, .018, .030, .045, .050]); X = np.zeros((m, n, 3))
    for i in range(m):
        for j in range(n):
            y = bot[j] + (top[j] - bot[j]) * s[i]; o = np.array([0, y, c(y)]); d = np.array([np.sin(a[j]), 0, np.cos(a[j])]); h = b.ray_cast(Vector(o + d * .30), Vector(-d), .30); r = np.linalg.norm(np.array(h[0]) - o) if h[0] is not None else .06; X[i, j] = o + d * min(r, .125)
    R = np.linalg.norm((X - np.array([0, 0, 0]))[..., [0, 2]] - np.stack([np.zeros_like(X[..., 1]), c(X[..., 1])], -1), axis=-1); Rs = gaussian_filter(R, (3, 2), mode=('nearest', 'wrap')); Rs = np.maximum(Rs, gaussian_filter(np.maximum(R, gaussian_filter(R, (6, 7), mode=('nearest', 'wrap'))), (2, 3), mode=('nearest', 'wrap'))); Rs = np.maximum(Rs, gaussian_filter(R, (1, 1), mode=('nearest', 'wrap')) + .0006); D = np.stack([np.sin(a), 0 * a, np.cos(a)], -1)[None]; ease = (.004 + .008 * ss(1, .55, s)) if up else np.full(m, .009); ce = np.stack([np.zeros_like(X[..., 1]), X[..., 1], c(X[..., 1])], -1); tgt = ce + D * (Rs + .0032)[..., None]; big = ce + D * (Rs + ease[:, None])[..., None]; ln = 1.35 if up else 1.75; stretch = np.interp(s, [0, .55, 1], [ln, ln, 1.0]) if up else np.full(m, ln)
    st = big.copy(); g = np.random.default_rng(5); st += D * (sum(np.sin(a[None] * q + s[:, None] * w_ + g.random() * 6) for q, w_ in ((3, 26), (4, 33), (5, 41), (2, 52))) * .0011 * (1 - ss(.9, 1, s))[:, None])[..., None]; Vr = big.copy(); dy = np.diff(big[..., 1], axis=0, prepend=big[:1, :, 1]) * stretch[:, None]; Vr[..., 1] = big[0, :, 1] + np.cumsum(dy, 0); Vr = Vr[..., [0, 1, 2]]
    pin = np.zeros((m, n)); pin[-2:] = 1 if up else .0; pin[-1] = 1 if up else .6; pin[:2] = .9
    if up: pin = np.maximum(pin, (ss(.70, .95, s)[:, None] * .5))
    F = ringfaces(m, n); F = F[:, ::-1]; w = HD.Head.neck(None, tgt.reshape(-1, 3)); Ms = np.repeat(CL.mats(np.repeat(np.eye(3)[None], 24, 0), PIV)[None], 150, 0); w36 = split(w); dmax = np.full(m * n, .034); P = CL.hang(st.reshape(-1, 3), F, Vr.reshape(-1, 3), tgt.reshape(-1, 3), pin.reshape(-1), w36, Ms, dmax, 1, ns=24, bend=2e-6, press=4e-7, she=2e-7, dmin=.0030, damp=.992, mu=.25, every=3); U = np.stack([np.repeat((a * .068)[None], m, 0), np.repeat((s * (top.mean() - bot.mean()) * ln)[:, None], n, 1)], -1).reshape(-1, 2); np.savez(f, P=P, F=F, U=U); return P, F, U
def obj(V, F): return look.mesh('t', V, F)
def app(o, typ, **kw):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('m', typ)
    for a, b in kw.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
def out(o):
    me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); F = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices)[:3] + [p.vertices[2]] for p in me.polygons]); bpy.data.objects.remove(o); return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype(float), F
def boot(s):
    """his foot, thicker and smoother; leather in panels, laces, a sole with a heel"""
    f = f'{W}/boot{s}_{SH.q_}.npz'; BV, BW = body['V'], body['W']; lg = BW[:, [ix['ft' + s], ix['to' + s], ix['sh' + s]]].sum(1); fc = CL.BF[((lg > .5) & (BV[:, 1] < .255))[CL.BF].all(1)]; u = np.unique(fc); re = -np.ones(len(BV), int); uid = u; re[u] = np.arange(len(u)); V = BV[u]; N = normals(V, re[fc]); a = PIV[ix['ft' + s]]; toe = body['e_toe' + s]; dr = toe - a; dr[1] = 0; dr = nz(dr); lat = np.array([dr[2], 0, -dr[0]]); L = lambda P: np.stack([(P - [a[0], 0, a[2]]) @ lat, P[:, 1], (P - [a[0], 0, a[2]]) @ dr], 1); G = lambda q: np.array([a[0], 0, a[2]]) + q[:, :1] * lat + q[:, 1:2] * [0, 1, 0] + q[:, 2:3] * dr
    V = V + N * .0085; o = obj(V, re[fc]); app(o, 'SOLIDIFY', thickness=-.012, offset=0); app(o, 'REMESH', mode='VOXEL', voxel_size=.0045); app(o, 'SMOOTH', factor=.5, iterations=18); V, F = out(o); q = L(V); t = ss(.09, .20, q[:, 2]); q[:, 1] = np.maximum(q[:, 1], .001) + .010 * t * ss(.0, .03, q[:, 1]) + .010 * np.clip((q[:, 2] - .13) / .1, 0, 1) ** 2; q[:, 0] *= 1 + .05 * t; V = G(q); fine = bvh(V, F)
    # leather: what is sewn on stands a little proud
    q = L(V); N = normals(V, F); heel = ss(-.012, -.028, q[:, 2]) * ss(.085, .075, q[:, 1] - .25 * q[:, 2]); cap_ = ss(.158, .166, q[:, 2]); side_ = ss(.020, .026, np.abs(q[:, 0] - .004)) * ss(.045, .052, q[:, 1] + .22 * (q[:, 2] - .05)) * ss(.115, .105, q[:, 2]) * ss(-.030, -.022, q[:, 2]); V = V + N * (.0017 * np.maximum(heel, cap_) + .0013 * side_)[:, None]; crease = np.exp(-((q[:, 2] - .128) / .012) ** 2) * ss(.03, .05, q[:, 1]) * np.sin(q[:, 2] * 700 + 2 * np.sin(q[:, 0] * 90)) + .8 * np.exp(-((q[:, 1] - .108) / .022) ** 2) * np.sin(q[:, 1] * 420 + 2.2 * np.sin(q[:, 0] * 70 + q[:, 2] * 40)); V = V + N * (crease * .0011)[:, None]
    ok = L(V[F].mean(1)); F = F[(ok[:, 1] > .004) & (ok[:, 1] < .225)]; o = obj(V, F); tr = 2600 * min(1, SH.q_ + .02) ** 1.1; app(o, 'TRIANGULATE'); app(o, 'DECIMATE', ratio=min(1, tr / len(o.data.polygons))); V, F = out(o); it = [piece(V, F, L(V)[:, [2, 1]] + np.c_[L(V)[:, 0], np.zeros(len(V))], .15, BOOT)]
    # the sole
    P = L(np.concatenate([V[V[:, 1] < .035]]))[:, [0, 2]]; H = P[ConvexHull(P).vertices]; c = H.mean(0); l = np.r_[H, H[:1]]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; n = N_(64, 20); uu = np.linspace(0, sl[-1], n, endpoint=False); O = np.stack([np.interp(uu, sl, l[:, 0]), np.interp(uu, sl, l[:, 1])], 1); O = gaussian_filter1d(O, 1.2, axis=0, mode='wrap'); T_ = nz(np.roll(O, -1, 0) - np.roll(O, 1, 0)); D = np.c_[T_[:, 1], -T_[:, 0]]; D *= np.sign((D * (O - c)).sum(1).mean()); wst = np.exp(-((O[:, 1] - .035) / .025) ** 2) * .005; rise = .010 * np.clip((O[:, 1] - .13) / .1, 0, 1) ** 2 + .007 * np.clip((O[:, 1] - .16) / .07, 0, 1) ** 2; R = []
    for y, off in ((-.024, -.002), (-.022, .0035), (-.010, .0048), (-.0085, .0030), (-.0070, .0052), (.010, .0050), (.0155, .0035), (.017, -.004)): yy = y + (.004 * np.exp(-((O[:, 1] - .035) / .028) ** 2) if y < -.02 else 0); R.append(np.c_[O[:, 0] + D[:, 0] * (off - wst), yy + rise, O[:, 1] + D[:, 1] * (off - wst)])
    V2 = np.concatenate(R); Fs = ringfaces(len(R), n); bt = cap(0, n, True); Q = G(V2); g0 = np.cross(Q[Fs[n * 4, 1]] - Q[Fs[n * 4, 0]], Q[Fs[n * 4, 2]] - Q[Fs[n * 4, 0]]); gc = Q[Fs[n * 4, 0]] - G(np.array([[c[0], 0, c[1]]]))[0]; fl = g0.dot(gc) < 0; Fs = np.concatenate([Fs, bt]); it.append(piece(Q, Fs[:, ::-1] if fl else Fs, np.c_[np.tile(uu, len(R)), np.repeat([0, .004, .015, .018, .021, .038, .044, .050], n)], np.repeat([.3, .6, .4, .1, .4, .3, .2, 0], n), SOLE))
    if SH.q_ > .5:
        for i in range(0, n, 3): it.append(rigid(box(.0085, .0125, .0034, .001, SOLE), G(np.array([[O[i, 0] + D[i, 0] * (.0035 - wst[i]), -.0165 + rise[i], O[i, 1] + D[i, 1] * (.0035 - wst[i])]]))[0], nz(np.cross([0, 1, 0], D[i, 0] * lat + D[i, 1] * dr)), (0, 1, 0), D[i, 0] * lat + D[i, 1] * dr))
        # laces, and the loops they run through
        def hit(x, u):
            """a point on the instep: x across, u from the toes (0) up the shin (1)"""
            z_, y_ = np.interp(u, [0, .45, 1], [.118, .060, .038]), np.interp(u, [0, .45, 1], [.085, .118, .225]); d = np.interp(u, [0, .45, 1], [-.20, -.65, -1.35]); v = nz(-np.array([0, np.cos(d + .9), np.sin(-d + .1)])) ; o = np.array([x, y_ + .06, z_ + .09]); v = nz(np.array([x * .75, y_ - .03, z_ - .02]) - o); h = fine.ray_cast(Vector(G(o[None])[0]), Vector(v[0] * lat + v[1] * np.array([0, 1., 0]) + v[2] * dr), .3); return (np.array(h[0]) - (v[0] * lat + v[1] * np.array([0, 1., 0]) + v[2] * dr) * .003) if h[0] is not None else None
        for i in range(6):
            u = i / 6 * .8; w_ = .021
            for sg in (-1, 1):
                a_, b_, m_ = hit(-sg * w_, u), hit(sg * w_, u + .11), hit(0, u + .055)
                if a_ is None or b_ is None or m_ is None: continue
                it.append(tube(spline([a_, (a_ + m_) / 2 + (m_ - (a_ + b_) / 2) * .4, m_ + nz(m_ - G(np.array([[0, .04, .03]]))[0]) * (.0012 + .001 * (sg > 0)), (b_ + m_) / 2 + (m_ - (a_ + b_) / 2) * .4, b_], 3), .0019, 6, CORD))
                it.append(rigid(turned([(.0042, 0), (.0042, .0014), (.0024, .0022)], 8, METAL), a_, nz(np.cross([0, 1, 0], nz(a_ - G(np.array([[0, .04, .03]]))[0]))), np.cross(nz(a_ - G(np.array([[0, .04, .03]]))[0]), nz(np.cross([0, 1, 0], nz(a_ - G(np.array([[0, .04, .03]]))[0]))))))
    p = join(it); BWt = cKDTree(BV[uid]); d, i = BWt.query(p['V'], k=6); w = 1 / (d + .004); m_ = np.zeros(24); m_[[ix['ft' + s], ix['to' + s], ix['sh' + s]]] = 1; w = (BW[uid][i] * w[..., None]).sum(1) * m_; return p, w / w.sum(1, keepdims=True)
def handframe(s):
    """from the hand's own space (tools/forge: fingers to -Z, back of the hand +Y, a right hand) to him standing straight"""
    m = -1 if s == 'L' else 1; r = RIG['rest']; a = [np.zeros(3), np.array(r['i1']), np.array(r['p1'])]; b = [PIV[ix['hd' + s]], body['e_idx' + s], body['e_pky' + s]]; fr = lambda p, h: (lambda x, y: np.stack([x, y, np.cross(x, y)], 1))(nz((p[1] + p[2]) / 2 - p[0]), nz(np.cross(np.cross((p[1] + p[2]) / 2 - p[0], h * (p[2] - p[1])), (p[1] + p[2]) / 2 - p[0]))); a = [v * [m, 1, 1] for v in a]; A = fr(a, 1); B_ = fr(b, 1); R = B_ @ A.T; return R, b[0], m
def glove(s, tris=9000):
    """the same glove he looks at himself, thinned: fingers still open, bones 24.. are the hand's own (t1..p3)"""
    z = np.load('/tmp/hero_glove.npz') if os.path.exists('/tmp/hero_glove.npz') else None
    return z
def build(q=1.):
    quality(q); parts = []; 
    for up in (False, True):
        P, F, U = gaiter(up); 
        if q < 1 or True:
            step = (2, 2) if q > .7 else (4, 4); m = len(P) // 128; I = np.arange(m * 128).reshape(m, 128); r = np.unique(np.r_[np.arange(0, m, step[0]), m - 1]); c = np.arange(0, 128, step[1]); sel = I[np.ix_(r, c)].ravel(); FF = ringfaces(len(r), len(c)); pp = piece(P[sel], FF, U[sel], 0, KNIT)
            # the seam under the arm of a tube: the pattern must not run backwards from the last column to the first
        parts.append(dict(name='gaiter_' + ('up' if up else 'dn'), group='gaiter_' + ('up' if up else 'dn'), p={**pp, 'mat': np.full(len(sel), KNIT)}, W=HD.Head.neck(None, pp['V'])))
    for s in 'LR': p, w = boot(s); parts.append(dict(name='boot' + s, group='body', p=p, W=w))
    return parts
if __name__ == '__main__':
    import kit; parts = build(float(sys.argv[1]) if len(sys.argv) > 1 else 1.); kit.COL[GLOW] = (.3, .5, .3); o = {a['name']: (a['p']['V'], a['p']['F'], (.5,) * 3, dict(colors=np.array([kit.COL[m] for m in a['p']['mat']]), rough=.8)) for a in parts}; print({a['name']: len(a['p']['F']) for a in parts}); h = HD.Head(); from PIL import Image; ims = []
    for i, (th, v) in enumerate(((HD.face(h, 0) + [o['gaiter_dn']], ((0, 1.60, .04), 25, 4, .9)), (HD.face(h, 2) + [o['gaiter_up']], ((0, 1.60, .04), 35, 4, .9)), ([o['bootL'], o['bootR']], ((.0, .06, .08), 40, 22, 1.15)), ([o['bootL']], ((.20, .07, .08), -60, 12, .62)))): look.shoot(f'/tmp/pt/sf{i}.jpg', th, [v], res=560, samples=20, ratio=1., lens=70); ims.append(Image.open(f'/tmp/pt/sf{i}.jpg'))
    w, hh = ims[0].size; sh = Image.new('RGB', (w * 4, hh)); [sh.paste(a, (i * w, 0)) for i, a in enumerate(ims)]; sh.save('/tmp/pt/soft.jpg', quality=90)
