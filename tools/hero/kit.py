"""What he wears over the uniform: plate carrier, belt, holster, pads, boots. build(q) -> parts [{name, group, piece, W}] standing straight."""
import sys, bpy; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from shapes import *; import shapes as SH
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter, gaussian_filter1d; from mathutils import Vector
class Kit:
    def __init__(k):
        z = np.load(W + '/suit2.npz'); k.S = np.load(W + '/rest.npz')['P']; k.SF = z['F']; k.sw = z['w']; k.sb = z['V']; n = [ix[b] for b in ('pelvis', 'spine1', 'spine2', 'chest', 'claL', 'claR', 'neck')]; tor = k.sw[:, n].sum(1); k.N = normals(k.S, k.SF); lo = smooth_w(k.sw, k.SF, 60); k.lw = lo / lo.sum(1, keepdims=True); k.tree = cKDTree(k.S)
        k.all = bvh(k.S[:], k.SF); f = k.SF[(tor[k.SF] > .55).all(1)]; k.tb = bvh(k.S, f); k.torso = Skin(k.tb, (0, .90, .03), (0, 1.50, .025), blur=(3, 3), top=(6, 5)); k.hips = Skin(bvh(k.S, k.SF[(k.sw[:, [ix[b] for b in ('uaL', 'uaR', 'faL', 'faR', 'twL', 'twR', 'hdL', 'hdR')]].sum(1)[k.SF] < .2).all(1)]), (0, .90, .025), (0, 1.08, .025), nt=24, blur=(1.5, 4), top=(3, 6)); k.leg, k.shin, k.arm = {}, {}, {}
        for s in 'LR':
            g = lambda *b, m=.5: bvh(k.S, k.SF[(k.sw[:, [ix[q + s] for q in b]].sum(1)[k.SF] > m).all(1)]); h, n_, a = PIV[ix['th' + s]], PIV[ix['sh' + s]], PIV[ix['ft' + s]]; L = g('th', 'sh', 'ft', m=.4); k.leg[s] = Skin(L, n_, h + (n_ - h) * .10, blur=(2, 3), top=(3, 5)); k.shin[s] = Skin(L, a + (n_ - a) * .15, n_ + (h - n_) * .35, blur=(2, 3), top=(3, 5)); sh, e, w_ = PIV[ix['ua' + s]], PIV[ix['fa' + s]], PIV[ix['hd' + s]]; k.arm[s] = Skin(g('ua', 'fa', 'tw', 'hd'), e, sh + (e - sh) * .12, blur=(1.5, 2), top=(2, 3)); k.arm['f' + s] = Skin(g('fa', 'tw', 'hd'), w_, e, blur=(1.5, 2), top=(2, 3))
        k.parts = []
    def near(k, V, keep=None, n=10):
        d, i = k.tree.query(V, k=n); w = 1 / (d + .004) ** 2; o = (k.lw[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        if keep: m = np.zeros(24); m[[ix[b] for b in keep]] = 1; o = o * m
        return o / np.maximum(o.sum(1, keepdims=True), 1e-9)
    def on(k, V, **w): o = np.zeros((len(V), 24)); [o.__setitem__((slice(None), ix[b]), v) for b, v in w.items()]; return o / o.sum(1, keepdims=True)
    def add(k, name, ps, W=None, group='body', solid=0., **o):
        """solid: a piece no larger than this moves as one, so that nothing sewn on it sinks in when he bends"""
        if solid:
            w = []
            for q in ps: x = W(q['V']); w.append(np.repeat(x.mean(0)[None], len(x), 0) if np.ptp(q['V'], axis=0).max() < solid else x)
            W = np.concatenate(w)
        p = join(ps) if isinstance(ps, list) else ps
        if isinstance(p['mat'], int): p = {**p, 'mat': np.full(len(p['V']), p['mat'])}
        k.parts.append(dict(name=name, group=group, p=p, W=k.near(p['V']) if W is None else k.on(p['V'], **W) if isinstance(W, dict) else W(p['V']) if callable(W) else W, **o)); return p
    # ------------------------------------------------------------------------------------------------ the plate carrier
    def carrier(k):
        CH = dict(chest=.80, spine2=.20); Fr = bent(.27, (0, 1.262, .172), tilt=-3); Bk = bent(.31, (0, 1.262, -.110), tilt=-2, back=True); R = 3
        cut = lambda V: np.stack([V[:, 0] * (1 - .36 * ss(.045, .165, V[:, 1])), V[:, 1], V[:, 2]], 1); half = lambda t: .140 * (1 - .36 * ss(.045, .165, t))
        def bag(P, back):
            it = [P(warp(pad(.280, .336, .026, r=.026, b=.007, puff=.003, mat=NYLON, k=4, m=(8, 9), rings=5), cut)), P(warp(at(binding(.280, .336, .026, z=.021, rad=.0042, k=4, m=(8, 9)), 0, 0, 0), cut)), P(warp(at(seam(.280, .336, .026, o=.0095, z=.0268, k=4, m=(8, 9)), 0, 0), cut))]
            for r in range(6 if back else 5): t = -.140 + r * .0375; w = 2 * half(t) - .030; it.append(P(at(molle(w), 0, t, .0275)))
            return it
        it = bag(Fr, False)
        # the panel at the top: a zipped pocket with loop on it, his side's flag, his name
        it += [Fr(at(pad(.168, .098, .013, r=.010, b=.004, puff=.003, mat=NYLON, k=3, m=(6, 4), rings=3), 0, .078, .027), .4), Fr(at(tag(.150, .058, LOOP, .0014), 0, .092, .0432), .4), Fr(at(seam(.168, .098, .010, o=.006, z=.0414, m=(6, 4)), 0, .078), .4), Fr(at(box(.140, .0052, .0026, .001, RUBBER), 0, .046, .0410), .4), Fr(at(tag(.074, .044, FLAG), -.030, .094, .0454), .4), Fr(at(tag(.050, .022, NAME), .040, .104, .0454), .4), Fr(at(tag(.026, .026, CROSS, r=.002), .038, .078, .0454), .4)]; it.append(Fr(bungee_(((.062, .046, .044), (.070, .040, .047), (.072, .028, .046), (.071, .018, .044)), .0014), .4))
        # three magazines, each in its own sleeve
        for i, s in enumerate((-.0885, 0, .0885)):
            tl = (-2, 0, 2)[i]; o = [pad(.080, .118, .033, r=.009, b=.007, puff=.0025, mat=NYLON, k=3, m=(4, 6), rings=3), seam(.080, .118, .009, o=.0075, z=.0332, m=(4, 6)), at(magazine(.062 + .005 * (i == 1)), 0, .082, .0045), at(binding(.080, .012, .004, z=.030, rad=.0028, m=(4, 1)), 0, .0555, 0)]
            for r in range(2): o.append(at(molle(.076, h=.024), 0, -.034 + r * .038, .0350))
            o += [bungee_(((-.022, .060, .036), (-.021, .098, .036), (-.012, .124, .030), (0, .129, .024), (.012, .124, .030), (.021, .098, .036), (.022, .060, .036))), at(pad(.017, .034, .0026, r=.004, b=.001, mat=WEB, k=2, m=(2, 3), rings=1, steps=1), 0, .119, .031)]
            for q in o: it.append(Fr(at(q, s, -.0935, .0275, turn=tl), .55))
        for s in (-1, 1): it.append(Fr(at(buckle(.028), s * .079, .150, .026, turn=-s * 4), .5))
        k.add('front', it, CH); it = bag(Bk, True)
        # the back: a flat pocket for water, a loop to drag him by
        it += [Bk(at(pad(.205, .230, .034, r=.022, b=.012, puff=.008, mat=NYLON, k=4, m=(6, 7), rings=4), 0, -.038, .027), .3), Bk(at(binding(.205, .230, .022, z=.012, rad=.003, k=4, m=(6, 7)), 0, -.038, .029), .3), Bk(at(tag(.110, .060, LOOP, .0016), 0, .020, .0665), .3), Bk(at(tag(.074, .044, FLAG), 0, .020, .0690), .3)]
        for r in range(3): it.append(Bk(at(molle(.170), 0, -.120 + r * .038, .0665), .3))
        for s in (-1, 1): it.append(Bk(at(strapflat(.014, .225), s * .074, -.038, .066), .3)); it.append(Bk(at(buckle(.020), s * .074, .060, .066), .3))
        a = np.linspace(0, np.pi, N_(12, 6)); pts = np.c_[-np.cos(a) * .042, .135 + np.sin(a) * .012, .030 + np.sin(a) * .036]; q = Bk(piece(pts, [[0, 0, 0, 0]]))['V']; up = nz(q - q.mean(0) * [1, 1, 1] + np.array([0, .02, .02])); hu = nz(np.cross(np.gradient(q, axis=0), [[0, 1., .25]])); it += [strap(q, np.repeat([[0, 1., .25]], len(q), 0), hu, .026, .005, mat=WEB), strap(q, np.repeat([[0, 1., .25]], len(q), 0), -hu, .026, .001, mat=WEB)]; k.add('back', it, CH)
        # shoulder straps, pads and what is clipped to them
        for s, sg in (('L', 1), ('R', -1)):
            zs = np.linspace(.112, -.082, 30); y = []
            for z_ in zs: x = sg * (.092 + .010 * np.sin((z_ + .08) / .19 * np.pi)); h = k.tb.ray_cast(Vector((x, 1.9, z_)), Vector((0, -1, 0))); y.append(h[0][1] if h[0] is not None and h[0][1] > 1.40 else np.nan)
            y = np.array(y); b = np.isnan(y); y[b] = np.interp(zs[b][::-1], zs[~b][::-1], y[~b][::-1])[::-1] if b.any() else y[b]; y = gaussian_filter1d(y, 3, mode='nearest') + .006; a_ = Fr(piece([[sg * .083, .150, .012], [sg * .084, .166, .010]], [[0, 1, 1, 1]]))['V']; b_ = Bk(piece([[-sg * .084, .166, .010], [-sg * .083, .150, .012]], [[0, 1, 1, 1]]))['V']; mid = np.c_[sg * (.092 + .010 * np.sin((zs + .08) / .19 * np.pi)), y, zs]; P = spline(np.r_[a_, mid[3:-3:4], b_], N_(5, 2)); P = gaussian_filter1d(P, 1.2 * q_(), axis=0, mode='nearest') if q_() > .5 else P
            T_ = nz(np.gradient(P, axis=0)); side = nz(np.cross(T_, [0, 0, 1.]) * 0 + np.array([1., 0, 0]) - T_ * T_[:, :1]); up = nz(np.cross(T_, side)); up *= np.where((up * (P - np.array([0, 1.30, .02]))).sum(1) < 0, -1, 1)[:, None]; n = len(P); u = np.linspace(0, 1, n); it = [strap(P, side, up, .040, .0050, mat=NYLON), strap(P + up * .005, side, up, .026, .0018, mat=WEB)]; m = slice(int(n * .20), int(n * .80)); it.append(strap(P[m] - up[m] * .003, side[m], up[m], .060 * (1 - .25 * np.abs(np.linspace(-1, 1, len(P[m]))) ** 3), .0105, mat=NYLON, wear=.2))
            def ride(q, u0, d=.012): i = int(u0 * (n - 1)); return rigid(q, P[i] + up[i] * d, side[i], -T_[i], up[i])
            it += [ride(buckle(.026), .13, .006), ride(box(.034, .008, .004, .0012, POLY), .24, .008), ride(box(.034, .008, .004, .0012, POLY), .80, .008)]
            if sg > 0:
                # the button he talks with, and its cable
                it += [ride(box(.036, .052, .015, .004, POLY), .22, .010), ride(at(turned([(.0118, 0), (.0118, .003), (.0095, .0045)], 18, RUBBER), 0, .006, .015), .22, .010), ride(at(box(.012, .050, .0035, .001, METAL), .0, .0, -.003), .22, .010)]; o = ride(piece([[.0, -.026, .008], [0, -.050, .012]], [[0, 1, 1, 1]]), .22, .010)['V']; e = Fr(piece([[.150, -.02, .0]], [[0, 0, 0, 0]]))['V'][0] + [.012, -.02, -.02]; it.append(tube(spline([o[0], o[1], o[1] + [.030, -.050, .004], (o[1] + e) / 2 + [.022, .0, .012], e], N_(5, 2)), .0024, 6, RUBBER))
            else: it += [ride(at(tourniquet(), turn=88), .30, .0105)]
            k.add('strap' + s, it, lambda V: k.near(V, ('chest', 'claL', 'claR', 'spine2')) * .55 + k.on(V, chest=1.) * .45)
        # round the sides
        T, y = k.torso, lambda v: v - .90
        for s, a0, a1 in (('L', 34, 150), ('R', -150, -34)):
            it = [T.band(y(yy), .040, .0085, d0=.004, a0=a0, a1=a1, na=22, mat=NYLON) for yy in (1.142, 1.190, 1.238)] + [T.band(y(yy), .024, .0030, d0=.0125, a0=a0 + 4, a1=a1 - 4, na=34, mat=WEB) for yy in (1.142, 1.190, 1.238)] + [T.lay(at(strapflat(.022, .135), 0, 0), a0 + (6 if s == 'L' else 110), y(1.190), .0125)]
            if s == 'L':
                q = [pad(.066, .120, .040, r=.010, b=.007, puff=.002, mat=NYLON, m=(3, 5), rings=2), seam(.066, .120, .010, o=.007, z=.0402, m=(3, 5)), at(box(.052, .060, .030, .004, POLY), 0, .078, .005), at(turned([(.0075, 0), (.0075, .012), (.0065, .013)], 14, POLY), -.0, .0), at(tag(.040, .018, LOOP), 0, -.022, .0425)]; q[3] = inside_out(warp(turned([(.0072, 0), (.0072, .013), (.006, .014)], 14, POLY), lambda V: np.stack([V[:, 0] - .013, .108 + V[:, 2], V[:, 1] + .021], 1))); q.append(inside_out(warp(turned([(.0055, 0), (.0055, .009), (.005, .010)], 12, POLY), lambda V: np.stack([V[:, 0] + .002, .108 + V[:, 2], V[:, 1] + .014], 1)))); q += [at(molle(.062), 0, -.036, .0412), at(strapflat(.018, .070), 0, .085, .0365), bungee_(((.017, .107, .020), (.017, .128, .020), (.018, .150, .018)), .0050, RUBBER), bungee_(((.018, .148, .018), (.021, .22, .012), (.024, .31, -.004), (.026, .42, -.030)), .0021, RUBBER)]
                it += [T.lay(e, 104, y(1.180), .0155, stiff=1.) for e in q]
            else:
                for i, a in enumerate((-78, -104)): it += [T.lay(e, a, y(1.172), .0155, stiff=.8) for e in ([pad(.062, .078, .040, r=.018, b=.014, puff=.006, mat=NYLON, k=4, m=(2, 3), rings=2), at(pad(.066, .046, .043, r=.016, b=.012, puff=.004, mat=NYLON, k=4, m=(2, 2), rings=2), 0, .020), at(strapflat(.018, .066), 0, -.004, .0465), at(turned([(.0068, 0), (.0068, .0025), (.005, .0035)], 14, BRASS), 0, -.018, .0490)])]
            k.add('side' + s, it, lambda V: k.near(V, ('chest', 'spine2', 'spine1')) * .5 + k.on(V, **CH) * .5, solid=.15)
    # ------------------------------------------------------------------------------------------------ belt, holster, pads
    def belt(k):
        H, y0 = k.hips, .985 - .90; y = y0; PL = dict(pelvis=.8, spine1=.2); it = [H.band(y, .046, .0066, d0=.005, na=72, mat=NYLON), H.band(y, .040, .0024, d0=.0120, na=100, mat=WEB)]; on = lambda q, a, d=.0115, st=.85, t=0.: it.append(H.lay(at(q, 0, t), a, y, d, stiff=st))
        for a in range(-170, 180, 20):
            if abs(a) > 25: on(box(.0032, .044, .0016, .0006, STITCH), a, .0118, 0)
        for q in (box(.060, .044, .0085, .003, METAL), at(box(.050, .030, .0030, .0015, METAL), 0, 0, .0085), at(box(.010, .018, .010, .003, METAL), .034, 0, .001), at(box(.010, .018, .010, .003, METAL), -.034, 0, .001)): on(q, 0, .0105, 1.)
        for a in (38, 55):                                                    # two pistol magazines
            for q in (pad(.037, .086, .026, r=.006, b=.005, puff=.001, mat=NYLON, m=(2, 4), rings=2), seam(.037, .086, .006, o=.0055, z=.0262, m=(2, 4)), at(box(.028, .034, .018, .002, METAL), 0, .054, .004), at(box(.031, .008, .021, .002, POLY), 0, .073, .003), at(strapflat(.013, .060), 0, -.006, .0268)): on(q, a, t=-.020)
        for q in (pad(.150, .110, .050, r=.030, b=.020, puff=.010, mat=NYLON, k=4, m=(4, 3), rings=3, sag=.15), at(pad(.152, .040, .054, r=.012, b=.010, puff=.003, mat=NYLON, m=(4, 2), rings=2), 0, .034), at(strapflat(.020, .085), 0, -.004, .062), at(buckle(.022), 0, -.012, .0625)): on(q, 152, t=-.030)
        for q in (pad(.092, .115, .048, r=.012, b=.010, puff=.004, mat=NYLON, k=3, m=(3, 4), rings=3), seam(.092, .115, .012, o=.011, z=.0490, m=(3, 4)), at(tag(.050, .050, CROSS), 0, .010, .0525), at(box(.094, .005, .050, .002, RUBBER), 0, -.034, .001), at(pad(.020, .030, .004, r=.004, b=.0015, mat=RED, k=2, m=(1, 2), rings=1), 0, .066, .030)): on(q, -152, t=-.030)
        for q in (pad(.040, .090, .024, r=.008, b=.006, puff=.002, mat=NYLON, m=(2, 4), rings=2), at(strapflat(.016, .070), 0, 0, .0255)): on(q, 82, t=-.022)
        on(at(tourniquet(), turn=90), -26, t=-.012); k.add('belt', it, lambda V: k.near(V, ('pelvis', 'spine1', 'spine2', 'thL', 'thR')) * .6 + k.on(V, **PL) * .4, solid=.21)
        # the pistol, low on the right leg
        L = k.leg['R']; T = L.L; it = []; a = -86; lay = lambda q, t, d=.006, st=1., tr=0.: it.append(L.lay(q, a, t, d, stiff=st, turn=tr)); th = T * .735
        lay(pad(.110, .150, .006, r=.022, b=.002, puff=.001, mat=SHELL, k=4, m=(4, 5), rings=3), th - .02, .004, .7); h = lambda V: np.stack([V[:, 0] * (1 - .20 * ss(.02, -.10, V[:, 1])), V[:, 1], V[:, 2]], 1); lay(warp(pad(.056, .180, .034, r=.012, b=.007, mat=SHELL, k=3, m=(3, 6), rings=2), h), th - .035, .012); lay(at(box(.030, .110, .036, .004, SHELL), .008, -.02, .001), th - .035, .012)
        for q in (at(box(.036, .030, .024, .003, METAL), 0, .066, .010), at(box(.030, .012, .010, .002, POLY), 0, .086, .022)): lay(q, th - .015, .012)
        g = [(0, 0), (.004, .020), (.012, .045), (.019, .070), (.022, .092)]; P = np.array([[-u, v, .018] for u, v in g]); it.append(L.lay(at(gripshape(), .000, .072, .011), a, th - .010, .012, stiff=1., turn=0)); lay(box(.040, .016, .010, .003, SHELL), th + .036, .044)
        up_ = [H.P(np.radians(-88), y0 - .01, .010), None]; for_ = L.P(np.radians(a), th + .060, .008); q = spline([H.P(np.radians(-88), y0 + .015, .012), H.P(np.radians(-88), y0 - .030, .014), for_ + (0, .010, 0), L.P(np.radians(a), th + .030, .010)], N_(5, 2)); it.append(strap(q, np.repeat([[0, 0, 1.]], len(q), 0), np.repeat([[-1., 0, 0]], len(q), 0), .040, .004, mat=WEB)); it.append(rigid(buckle(.036), (H.P(np.radians(-88), y0 - .030, .017) + for_) / 2 + [-.004, .004, 0], (0, 0, -1), (0, 1, 0))) if False else None
        L2 = k.shin['R']; hy = PIV[ix['thR']][1]; ky = PIV[ix['shR']][1]; tt = lambda t: T * (1 - t / (.445 / .90)) if False else None
        for t in (.150, .262): u = (1 - t * .90 / .445) * T / (1 - .10) if False else None
        ln = np.linalg.norm(PIV[ix['thR']] - PIV[ix['shR']]); full = ln + np.linalg.norm(PIV[ix['shR']] - PIV[ix['ftR']])
        for t in (.150, .262): it.append(L.band(ln - t * full, .030, .0030, d0=.0015, na=48, mat=WEB)); it.append(L.lay(buckle(.026), -8, ln - t * full, .004, stiff=.9, turn=90))
        k.add('holster', it, lambda V: k.near(V, ('thR', 'pelvis')) * .3 + k.on(V, thR=1.) * .7, solid=.24)
        for s, sg in (('L', 1), ('R', -1)):
            # knees
            K = k.shin[s]; a_ = PIV[ix['ft' + s]]; n_ = PIV[ix['sh' + s]]; ll = np.linalg.norm(n_ - a_); off = ll * .15; kt = ll - off + .002; it = []; dome = lambda w, h, z: (lambda V: np.stack([V[:, 0] * (1 - .20 * (2 * V[:, 1] / h) ** 2), V[:, 1], V[:, 2] + (V[:, 2] > .001) * z * np.clip(1 - (2 * V[:, 0] / w) ** 2 * .8 - (2 * V[:, 1] / h) ** 2 * .8, 0, 1)], 1)); lay = lambda q, d=.004, st=.35, t=0.: it.append(K.lay(at(q, 0, t), 0, kt, d, stiff=st))
            lay(warp(pad(.152, .196, .012, r=.045, b=.006, mat=NYLON, k=5, m=(3, 5), rings=4), dome(.152, .196, .006))); lay(warp(at(binding(.152, .196, .045, z=.006, rad=.003, k=5, m=(3, 5)), 0, 0), dome(.152, .196, 0))); lay(warp(pad(.112, .142, .010, r=.040, b=.005, mat=SHELL, k=5, m=(3, 4), rings=4), dome(.112, .142, .014)), .0185)
            for r in (-.036, -.012, .012, .036): lay(warp(pad(.074 - 14 * r * r, .010, .0045, r=.004, b=.002, mat=RUBBER, k=2, m=(5, 1), rings=1), lambda V, r=r: np.stack([V[:, 0], V[:, 1] + r, V[:, 2] + .0135 * np.clip(1 - (2 * V[:, 0] / .112) ** 2 * .8 - (2 * r / .142) ** 2 * .8, 0, 1)], 1)), .0285)
            kw = k.on(np.zeros((1, 3)), **{'th' + s: .5, 'sh' + s: .5})[0]; np_ = len(it); fl = ln + ll
            for t in (.418, .590): yy = fl * (1 - t) - off; it.append(K.band(yy, .026, .0028, d0=.0012, na=48, mat=WEB)); it.append(K.lay(buckle(.022), sg * 78, yy, .0036, stiff=.9, turn=90))
            k.add('knee' + s, it, np.concatenate([np.repeat(kw[None], len(q['V']), 0) if i < np_ else (lambda x: np.repeat(x.mean(0)[None], len(x), 0) if np.ptp(q['V'], axis=0).max() < .06 else x)(k.near(q['V'], ('th' + s, 'sh' + s))) for i, q in enumerate(it)]))
            # trouser pockets, sleeve pockets
            L = k.leg[s]; it = [L.lay(q, sg * 84, L.L * (.36 if s == 'L' else .30), -.001, stiff=.12) for q in (pad(.150, .175, .013, r=.008, b=.005, puff=.004, mat=CAMO, k=2, m=(5, 6), rings=3), seam(.150, .175, .008, o=.004, z=.0135, k=2, m=(5, 6)), at(pad(.158, .056, .0170, r=.006, b=.003, puff=.001, mat=CAMO, k=2, m=(5, 2), rings=2), 0, .066), at(seam(.158, .056, .006, o=.004, z=.0175, k=2, m=(5, 2)), 0, .066))]; k.add('cargo' + s, it, lambda V, s=s: k.near(V, ('th' + s, 'pelvis', 'sh' + s)))
            A = k.arm[s]; it = [A.lay(q, sg * 88, A.L * (.36 if s == 'L' else .56), -.0005, stiff=.10) for q in ((pad(.100, .118, .0065, r=.006, b=.003, puff=.002, mat=CAMO, k=2, m=(4, 5), rings=3), seam(.100, .118, .006, o=.0035, z=.0068, k=2, m=(4, 5)), at(tag(.082, .080, LOOP), 0, -.012, .0085), at(tag(.074, .044, FLAG if s == 'R' else CROSS), 0, .002, .0106), at(tag(.060, .020, NAME), 0, -.036, .0106)) if s == 'R' else (pad(.094, .070, .0060, r=.006, b=.003, puff=.002, mat=CAMO, k=2, m=(4, 3), rings=2), seam(.094, .070, .006, o=.0035, z=.0063, k=2, m=(4, 3))))]; k.add('sleeve' + s, it, lambda V, s=s: k.near(V, ('ua' + s, 'cla' + s, 'fa' + s)))
        # the band with the name of his side
        A = k.arm['L']; a1, b1 = PIV[ix['uaL']], PIV[ix['faL']]; lu = np.linalg.norm(b1 - a1); lf = lu + np.linalg.norm(PIV[ix['hdL']] - b1); p = A.band(lu - .235 * lf, .058, .0022, d0=.0032, na=56, mat=BAND); u = p['uv']; p['uv'] = np.c_[u[:, 0] / u[:, 0].max(), u[:, 1] / .058 + .5]; k.add('band', [p], lambda V: k.near(V, ('uaL', 'claL', 'faL')))
    def pack(k):
        Bk = bent(.40, (0, 1.262, -.110), tilt=-2, back=True); it = [Bk(at(q, 0, .0, .060), .6) for q in (pad(.265, .390, .120, r=.050, b=.040, puff=.016, mat=NYLON, k=5, m=(5, 7), rings=4, taper=.10), at(binding(.250, .374, .046, z=.085, rad=.0035, k=5, m=(5, 7)), 0, 0), at(pad(.205, .200, .050, r=.030, b=.020, puff=.010, mat=NYLON, k=4, m=(5, 5), rings=3, taper=.1), 0, -.070, .118), at(pad(.190, .075, .030, r=.020, b=.012, puff=.004, mat=NYLON, k=4, m=(5, 2), rings=2), 0, .105, .110), at(tag(.090, .050, LOOP), 0, .108, .1445), at(tag(.074, .044, FLAG), 0, .108, .1470))]
        for r in range(4): it.append(Bk(at(molle(.180), 0, -.135 + r * .038, .240), .6))
        for s in (-1, 1): it += [Bk(at(strapflat(.020, .360), s * .100, 0, .182), .6), Bk(at(buckle(.022), s * .100, .045, .184), .6)] + [Bk(at(pad(.050, .200, .045, r=.018, b=.014, puff=.006, mat=NYLON, k=3, m=(2, 5), rings=2), s * .140, -.060, .085), .6)]
        k.add('pack', it, dict(chest=.8, spine2=.2), group='pack')
def q_(): return SH.q_
def bungee_(p, r=.0022, mat=CORD): return tube(spline(p, N_(5, 2)), r, 6, mat)
def strapflat(w, h, mat=3): m = N_(h / .02); y = np.linspace(-h / 2, h / 2, m + 1); return strap(np.c_[np.zeros(m + 1), y, np.zeros(m + 1)], np.repeat([[1., 0, 0]], m + 1, 0), np.repeat([[0, 0, 1.]], m + 1, 0), w, .0020, mat=mat)
def tourniquet():
    """rolled flat: webbing over webbing, the rod that tightens it, a clip, a white tag for the hour"""
    a = np.linspace(0, 2 * np.pi, N_(20, 10)); P = np.c_[np.clip(np.cos(a) * .072, -.060, .060), np.zeros(len(a)), .009 + np.sign(np.sin(a)) * np.minimum(np.abs(np.sin(a)) * .02, .008)]; T_ = nz(np.gradient(P, axis=0)); up = nz(np.cross(T_, [0, 1., 0])); up *= np.where((up * (P - [0, 0, .009])).sum(1) < 0, -1, 1)[:, None]; r = tube(np.c_[np.linspace(-.042, .042, 9), np.zeros(9), np.full(9, .0235)], np.r_[.0025, np.full(7, .0040), .0025], 10, POLY); return join([strap(P, np.repeat([[0, 1., 0]], len(P), 0), up, .036, .0032, mat=CORD), r, at(box(.022, .040, .0065, .002, POLY), .030, 0, .018), at(box(.030, .042, .0050, .002, POLY), -.028, 0, .018), at(tag(.020, .034, STITCH), .004, 0, .0195), at(box(.012, .024, .012, .002, POLY), .030, 0, .019)])
def gripshape():
    """a pistol's grip, with the foot of its magazine"""
    n = N_(14, 8); a = 2 * np.pi * np.arange(n) / n; rows = []; 
    for t in np.linspace(0, 1, N_(7, 4)): w = .0255 + .002 * np.cos(t * 6); x = .024 * t; se = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75; rows.append(np.c_[se[0] * w * .92 + x, np.full(n, t * .088 - .010), se[1] * .0142 + .018])
    V = np.concatenate(rows); g = piece(V, np.concatenate([ringfaces(len(rows), n)[:, ::-1], cap((len(rows) - 1) * n, n, True)]), np.c_[np.tile(a * .02, len(rows)), V[:, 1]], .15, RUBBER); f = pad(.058, .012, .032, r=.004, b=.003, mat=POLY, k=2, m=(2, 1), rings=1, back=True); return join([g, at(f, .025, .083, .002)])
def build(q=1.):
    quality(q); k = Kit() if not hasattr(build, 'k') else build.k; build.k = k; k.parts = []; k.carrier(); k.belt(); k.pack(); return k
COL = {NYLON: (.20, .17, .12), WEB: (.26, .22, .155), POLY: (.028, .028, .030), METAL: (.20, .20, .20), RUBBER: (.022, .022, .022), LENS: (.02, .03, .04), SKIN: (.55, .33, .23), BOOT: (.25, .18, .11), LOOP: (.17, .145, .10), KNIT: (.20, .18, .13), HAIR: (.06, .04, .025), EYE: (.8, .8, .8), CAMO: (.36, .32, .22), STITCH: (.42, .36, .26), FLAG: (.45, .12, .10), NAME: (.5, .47, .38), GLOVE: (.16, .13, .09), CORD: (.05, .05, .045), BAND: (.62, .16, .03), SOLE: (.035, .032, .03), SHELL: (.23, .195, .14), BRASS: (.45, .33, .12), RED: (.55, .04, .03), FOAM: (.03, .03, .03), CROSS: (.40, .37, .30), CLOTH: (.36, .32, .22)}
def scene(k, groups=('body',), suit=True, pose=None):
    """for a look at it"""
    out = []; tr = 0
    for a in k.parts:
        if a['group'] not in groups: continue
        p = a['p']; V = p['V']; tr += sum(1 if f[2] == f[3] else 2 for f in p['F'])
        if pose: V = skin(V, split(a['W']), *pose)
        c = np.array([COL[m] for m in p['mat']]); out.append((V, p['F'], (.5, .5, .5), dict(colors=c, rough=.8)))
    if suit: V = k.S if not pose else skin(k.S, split(k.sw), *pose); out.append((V, k.SF, COL[CLOTH], dict(rough=.9)))
    return out, tr
if __name__ == '__main__':
    import look, time; t = time.time(); k = build(float(sys.argv[1]) if len(sys.argv) > 1 else 1.); th, tr = scene(k); print('built', round(time.time() - t, 1), 's', tr, 'triangles', {a['name']: len(a['p']['F']) for a in k.parts}); look.shoot('/tmp/pt/kit.jpg', th, [((0, 1.0, .05), 18, 5, 3.0), ((0, 1.0, .0), -152, 8, 3.0), ((0, 1.26, .15), 12, 4, 1.05), ((0, 1.26, -.05), 195, 8, 1.15), ((-.10, .85, .0), -62, 4, 1.25), ((.05, .62, .08), 38, 5, 1.35)], res=700, samples=24, cols=3, ratio=1.15)
