"""Finds how the hands hold things. The gloved hand is wrapped onto the real weapon surface: every joint is bent until the
pads touch, nothing sinks in, and the trigger finger, thumb and palm are where they belong. Left-hand grips are solved in a mirror.
This one does the launcher's trigger hand, the grenade, the mounted gun and the detonator; hold.py does the rifle and the pistol.
usage: grip.py <work dir with rig.json, glove.npz> <geometry dir> src/grips.json [name ...]"""
import sys, os, json, math, numpy as np
from scipy.ndimage import distance_transform_edt, label, binary_dilation, map_coordinates, gaussian_filter
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
WD, GD, OUT = sys.argv[1:4]; rig = json.load(open(WD+'/rig.json')); B = rig['bones']; IX = {b: i for i, b in enumerate(B)}; J = {k: np.array(v) for k, v in rig['rest'].items()}; TL = {k: np.array(v) for k, v in rig['tail'].items()}; FX = {k: np.array(v) for k, v in rig['flex'].items()}; SP = {k: np.array(v) for k, v in rig['spread'].items()}
FN = 'timrp'; NA = 5*4+1                                                      # angles: thumb [abduct, roll, bend1, bend2, bend3], then per finger [spread, bend1, bend2, bend3]
def rod(a, t): t = np.radians(t); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def bones(q):
    """21 angles (degrees) -> rotation and offset for hand bones 3..18, in hand space"""
    R = np.repeat(np.eye(3)[None], 19, 0); T = np.zeros((19, 3))
    def put(n, r, par): j = J[n]; i, p = IX[n], par; R[i] = R[p] @ r; T[i] = R[p] @ (j - r @ j) + T[p]
    d = J['t2']-J['t1']; d = d/np.linalg.norm(d); put('t1', rod(SP['t1'], q[0]) @ rod(d, q[1]) @ rod(FX['t1'], q[2]), 3); put('t2', rod(FX['t2'], q[3]), IX['t1']); put('t3', rod(FX['t3'], q[4]), IX['t2'])
    for k, f in enumerate('imrp'): a = q[5+4*k:9+4*k]; put(f+'1', rod(SP[f+'1'], a[0]) @ rod(FX[f+'1'], a[1]), 3); put(f+'2', rod(FX[f+'2'], a[2]), IX[f+'1']); put(f+'3', rod(FX[f+'3'], a[3]), IX[f+'2'])
    return R, T
g = np.load(WD+'/glove.npz'); _u = np.unique(np.round(g['P'], 5), axis=0, return_index=True)[1]; HP, HN, HW = g['P'][_u].astype(float), g['N'][_u].astype(float), g['W'][_u].astype(float); keep = HP[:, 2] < .012; HP, HN, HW = HP[keep], HN[keep], HW[keep]; HW[:, 2] = 0; HW[:, 3] += 1e-9; HW /= HW.sum(1, keepdims=True)
_o = np.random.default_rng(1).permutation(len(HP)); sub = np.sort(_o[:4200]); hp, hn, hw = HP[sub], HN[sub], HW[sub]
def pose(q, P=hp, W=hw): R, T = bones(q); X = np.zeros_like(P); [X.__iadd__(W[:, i:i+1]*(P @ R[i].T + T[i])) for i in range(3, 19)]; return X
# where each point sits: finger, joint number along it, palm side
def where(P, N, W):
    fw = np.stack([W[:, IX[f+'1']:IX[f+'1']+3].sum(1) for f in FN], 1); fi = fw.argmax(1); on = fw.max(1) > .55; s = np.zeros(len(P)); pal = -N[:, 1].copy()
    for i, f in enumerate(FN):
        p = [J[f+'1'], J[f+'2'], J[f+'3'], TL[f+'3']]; m = on & (fi == i); best = np.full(len(P), 9.)
        for k in range(3): a, b = p[k], p[k+1]; L = np.linalg.norm(b-a); d = (b-a)/L; t = (P-a) @ d; r = np.linalg.norm(P-a-d*np.clip(t, 0, L)[:, None], axis=1); u = m & (r < best); best[u] = r[u]; s[u] = k+t[u]/L; pal[u] = -(N @ SP[f+str(k+1)])[u]
    return fi, on, s, pal
fi, on, su, pal = where(hp, hn, hw); reg = {}
for i, f in enumerate(FN):
    for k in range(3): reg[f+str(k+1)] = np.nonzero(on & (fi == i) & (su > k+(.2 if k else .35)) & (su < k+(.85 if k < 2 else 1.02)) & (pal > .72))[0]
    reg[f+'s'] = np.nonzero(on & (fi == i) & (su > 2.15) & (su < 2.8) & (pal > .3))[0]
x, y, z = hp.T*1000; pm = ~on & (pal > .55); reg['heel'] = np.nonzero(pm & (x > 6) & (z < -8) & (z > -48))[0]; reg['pads'] = np.nonzero(pm & (z < -72))[0]; reg['mid'] = np.nonzero(pm & (np.abs(x) < 16) & (z < -34) & (z > -72))[0]; reg['thenar'] = np.nonzero((hw[:, IX['t1']] > .35) & (pal > .5))[0]; w0 = (J['t2']*.5+J['i1']*.5); reg['web'] = np.nonzero(np.linalg.norm(hp-w0, axis=1) < .017)[0]
class SDF:
    """signed distance to a weapon, sealed so the hand can never be 'inside' a hollow part"""
    def __init__(s, parts, lo, hi, h=.0012, mirror=False, seal=2):
        T = np.concatenate([np.fromfile(f'{GD}/{p}.f32', np.float32).reshape(-1, 3, 3).astype(float) for p in parts]); T = T*np.array([-1, 1, 1]) if mirror else T; s.T = T; s.lo, s.h = np.array(lo, float), h; n = np.ceil((np.array(hi)-lo)/h).astype(int)+1; m = ((T.max(1) > s.lo) & (T.min(1) < np.array(hi))).all(1); T = T[m]; V = np.zeros(n, bool); L = np.maximum(np.linalg.norm(T[:, 1]-T[:, 0], axis=1), np.linalg.norm(T[:, 2]-T[:, 0], axis=1)); L = np.maximum(L, np.linalg.norm(T[:, 2]-T[:, 1], axis=1))
        for t, l in zip(T, L): k = max(2, int(l/(h*.7))+1); u, v = np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, k)); a = (u+v) <= 1.0001; u, v = u[a], v[a]; p = t[0]+u[:, None]*(t[1]-t[0])+v[:, None]*(t[2]-t[0]); i = np.round((p-s.lo)/h).astype(int); i = i[((i >= 0) & (i < n)).all(1)]; V[i[:, 0], i[:, 1], i[:, 2]] = True
        D = binary_dilation(V, iterations=seal) if seal else V; lab, k = label(~D); edge = np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])); out = np.isin(lab, edge[edge > 0]); solid = ~out
        if seal: solid = distance_transform_edt(solid) > seal+.2
        solid |= V; s.D = ((distance_transform_edt(~solid)-distance_transform_edt(solid))*h).astype(np.float32); s.D = gaussian_filter(s.D, .6)
    def __call__(s, P): return map_coordinates(s.D, ((P-s.lo)/s.h).T, order=1, mode='nearest')
LO = np.array([-38, -45, -14, -12, -18] + [-16, -18, -2, -2]*4, float); HI = np.array([42, 50, 45, 62, 78] + [16, 95, 108, 78]*4, float)
def solve(sdf, R0, t0, q0, touch, aim=(), skin=.0008, soft=.0016, keep=1., wrist=(1., 1.), it=70, free=None, extra=None, reach=False):
    """touch: {region: gap in mm wanted}; aim: [(region, point, weight, normal?)]; R0,t0 = first guess of the hand on the weapon"""
    q0 = np.array(q0, float); m = np.ones(NA, bool) if free is None else free; al = np.where(pal > .2, soft, skin)
    def unpack(v): q = q0.copy(); q[m] = q0[m]+v[6:]*30; return R0 @ Ro.from_rotvec(v[3:6]).as_matrix(), t0+v[:3]*.03, q
    pw = [1.3]
    def f(v):
        R, t, q = unpack(v); X = pose(q) @ R.T + t; d = sdf(X); pen = np.minimum(d+al, 0)*1000; o = [pen*pw[0]]
        for r, gap in touch.items():
            w = 1.
            if isinstance(gap, tuple): gap, w = gap
            e = d[reg[r]]*1000-gap; k = 1.2; mn = -np.log(np.mean(np.exp(-k*np.clip(e, -20, 40))))/k; av = np.mean(np.clip(e, -3, 14)); o.append([mn*2.6*w, av*.9*w])
        for r, p, w in aim: c = X[reg[r]].mean(0); o.append((c-p)*1000*w)
        lim = np.r_[np.minimum(q-LO, 0), np.maximum(q-HI, 0)]*.8; pr = (q-q0)*.055*keep; cp = [(q[8+4*k]-.62*q[7+4*k])*.045 for k in range(4)]; sm = [(q[6+4*k]-q[10+4*k])*.02 for k in range(1, 3)]; o += [lim, pr, cp, sm, v[:3]*9*wrist[0], v[3:6]*14*wrist[1]]
        if extra: o.append(extra(X, R, t, q))
        return np.concatenate([np.ravel(a) for a in o])
    n = 6+int(m.sum()); v0 = np.zeros(n)
    if reach:                                                           # find the spot first, then respect the metal
        for w_ in (.02, .25): pw[0] = w_; v0 = least_squares(f, v0, method='trf', diff_step=2e-3, max_nfev=40, loss='soft_l1', f_scale=6.).x
        pw[0] = 1.3
    r = least_squares(f, v0, method='trf', diff_step=2e-3, max_nfev=it, x_scale=1.0, loss='soft_l1', f_scale=6.); R, t, q = unpack(r.x); X = pose(q) @ R.T + t; d = sdf(X); return R, t, q, dict(cost=round(float(r.cost), 1), deepest=round(float(d.min()*1000), 2), sunk=int((d < -.002).sum()), touch={k: round(float(d[reg[k]].min()*1000), 1) for k in touch})
def frame(fingers, back):
    """hand rotation from where the fingers point and where the back of the hand faces"""
    z = -np.array(fingers, float); z /= np.linalg.norm(z); y = np.array(back, float); y -= z*y.dot(z); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)
def seat(R, region, p): return np.array(p, float) - R @ hp[reg[region]].mean(0)
F = lambda t, i, m, r, p: list(t)+list(i)+list(m)+list(r)+list(p)
def save(o, f): open(f, 'w').write('{\n'+',\n'.join(f'"{k}": '+json.dumps(o[k], separators=(',', ':')) for k in sorted(o))+'\n}\n')       # one hold a line
#--- grips
done = json.load(open(OUT)) if os.path.exists(OUT) else {}; want = sys.argv[4:]; SD = {}
def sd(k, *a, **b):
    if k not in SD: SD[k] = SDF(*a, **b)
    return SD[k]
def put(name, R, t, q, parts, left=False, info=None, **k): done[name] = dict(R=np.round(R, 5).tolist(), t=np.round(t, 5).tolist(), q=np.round(q, 2).tolist(), left=left); print(f'{name:9s}', info, 'q', np.round(q).astype(int).tolist(), flush=True)
def hold(name, sdf, parts, R0, t0, q0, touch, aim=(), left=False, look=None, move=None, tries=1, **k):
    """tries > 1: from several slightly different starts, keep the best"""
    best = None; rg = np.random.default_rng(8)
    for n in range(tries):
        dr = rg.normal(0, .16, 3)*(n > 0); dt = rg.normal(0, .007, 3)*(n > 0); dq = rg.normal(0, 7, NA)*(n > 0); s_ = solve(sdf, R0 @ Ro.from_rotvec(dr).as_matrix(), np.array(t0, float)+dt, np.array(q0)+dq, touch, aim, **k)
        if best is None or s_[3]['cost']+8*max(0, -s_[3]['deepest']-3.5) < best[3]['cost']+8*max(0, -best[3]['deepest']-3.5): best = s_
    R, t, q, i = best; put(name, R, t, q, parts, left, i, **({'look': look} if look else {}), **({'move': move} if move else {})); return R, t, q
mask = lambda fs: np.array([('t' in fs)]*5 + sum([[f in fs]*4 for f in 'imrp'], []))
def finger(name, base, sdf, fs, q0, aim, touch={}, left=False, look=None, **k):
    """only the named fingers move; the hand stays where it is"""
    b = done[base]; q = np.array(b['q']); m = mask(fs); q[m] = np.array(q0, float); R, t, q, i = solve(sdf, np.array(b['R']), np.array(b['t']), q, touch, aim, free=m, wrist=(400, 400), **k); put(name, np.array(b['R']), np.array(b['t']), q, None, left, i); return q
def go(n): return not want or any(w == n or (w.endswith('*') and n.startswith(w[:-1])) for w in want)
MX = np.array([-1, 1, 1.]); a_ = math.radians
# ---- AT4: right hand over the firing mechanism, two fingers on the safety catch and the thumb on the red button; left hand under the tube
A5 = ['at4_main', 'at4_cock', 'at4_safe', 'at4_btn']; a4 = lambda: sd('a4', A5, (-.12, -.16, -.17), (.20, .16, .20), h=.0014)
if go('a_hold'): R0 = frame((-.30, .88, -.36), (.92, .32, .02)); hold('a_hold', a4(), A5, R0, seat(R0, 'mid', (.060, -.004, -.006)), F((20, -6, 4, 16, 12), (6, 18, 26, 16), (1, 22, 30, 18), (-3, 26, 32, 18), (-7, 30, 34, 20)), {'mid': (1, .7), 'pads': (1, .6), 'heel': (3, .3), 'i3': (0, .8), 'm3': (0, .8), 'r3': (0, .8), 'p3': (0, .8), 'i2': (2, .3), 'm2': (2, .3), 'r2': (2, .3)}, [('t3', np.array([.0400, .0745, -.006]), 1.4), ('i3', np.array([.004, .0600, -.036]), .9), ('m3', np.array([.006, .0530, -.058]), .5)], look=[.03, .03, .0], keep=1.0, tries=8, reach=True, extra=lambda X, R, t, q: np.concatenate([[(q[6+4*i+j]-q[10+4*i+j])*.11 for i in range(3) for j in range(3)], [(q[5+4*i]-v)*.16 for i, v in enumerate((3, 0, -3, -6))]]))      # the palm flat on the side of the tube, fingers over the top in front of the mechanism, thumb behind them on the button, the elbow below
if go('a_press'): finger('a_press', 'a_hold', sd('a4n', ['at4_main', 'at4_cock', 'at4_safe'], (-.12, -.16, -.17), (.20, .16, .20), h=.0014), 't', done['a_hold']['q'][:5], [('t3', np.array([.0385, .0705, -.014]), 2.2)], soft=.0012, keep=.3)
# ---- grenade: lever under the palm, thumb over the fuze
if go('f_hold'):      # as the Army teaches left-handers: the grenade upside down, the lever under the thumb between its first and second joints, the fingers round behind, the ring's side away from the palm
    reg['web'] = np.argsort(np.linalg.norm(hp-np.array([-.045, -.036, -.070]), axis=1))[:40]; R0 = frame((-.60, -.30, .74), (.78, 0, .62)); hold('f_hold', sd('fr', ['frag_main', 'frag_lever'], (-.10, -.12, -.14), (.14, .12, .14), mirror=True), ['frag_main', 'frag_lever'], R0, seat(R0, 'mid', (.0290, -.006, .014)), F((40, 4, 10, 20, 14), (6, 50, 40, 24), (1, 52, 46, 28), (-3, 52, 50, 30), (-8, 54, 52, 30)), {'mid': (0, .8), 'pads': (0, 1.), 'thenar': (0, .8), 'web': (1, .9), 'i1': (1, .5), 'i3': 0, 'i2': (0, .6), 'm3': 0, 'm2': (0, .6), 'r3': 0, 'r2': (0, .6), 'p3': (0, .5), 't3': 0, 't2': (0, .6)}, [('t3', np.array([-.0160, -.008, -.0325]), 1.0), ('t2', np.array([.0060, -.007, -.0370]), .8)], left=True, look=[0, 0, 0], keep=1.0, tries=6, reach=True, wrist=(5., .6))
if go('f_up'):        # the way everybody knows it, and the way it reads at once from the player's eye: upright in the fist, the fuze standing out over thumb and forefinger, the lever under the thumb
    reg['web'] = np.argsort(np.linalg.norm(hp-np.array([-.045, -.036, -.070]), axis=1))[:40]; R0 = frame((.10, .06, 1), (-1, .10, .06)); hold('f_up', sd('fru', ['frag_main', 'frag_lever'], (-.14, -.12, -.14), (.10, .12, .14), mirror=True), ['frag_main', 'frag_lever'], R0, seat(R0, 'mid', (-.0300, -.006, -.004)), F((34, 4, 12, 24, 16), (6, 46, 42, 26), (1, 48, 48, 30), (-3, 50, 52, 32), (-8, 54, 54, 32)), {'mid': (0, .8), 'pads': (0, 1.), 'thenar': (0, .7), 'i3': 0, 'i2': (0, .6), 'm3': 0, 'm2': (0, .6), 'r3': 0, 'r2': (0, .6), 'p3': (0, .6), 't3': 0, 't2': (0, .5)}, [('t3', np.array([-.0030, .0150, -.0350]), 1.0), ('t2', np.array([-.0190, .0110, -.0270]), .6), ('i3', np.array([.0230, .0150, .0060]), .5)], left=True, look=[0, 0, 0], keep=1.0, tries=8, reach=True, wrist=(5., .8))
# ---- the heavy gun: one hold serves both hands (the grips mirror each other). Fingers round the outside, thumb on the butterfly between them
f5 = lambda: sd('f5', ['fifty_main'], (-.07, -.15, .36), (.18, .15, .68), h=.0014); f5t = lambda: sd('f5t', ['fifty_main', 'fifty_trig'], (-.07, -.15, .36), (.18, .15, .68), h=.0014); F5 = ['fifty_main', 'fifty_trig']
if go('m_hold'): R0 = frame((.46, .10, -.88), (.88, .02, .46)); hold('m_hold', f5t(), F5, R0, seat(R0, 'mid', (.070, -.022, .514)), F((30, 10, 8, 12, 14), (4, 48, 60, 32), (1, 50, 62, 34), (-1, 52, 64, 36), (-4, 54, 64, 36)), {'mid': 0, 'pads': (0, .6), 'i2': 0, 'i3': 0, 'm2': 0, 'm3': 0, 'r2': 0, 'r3': 0, 'p2': 0, 'p3': 0, 't3': (1, .7)}, [('t3', np.array([.0235, .0135, .4895]), 1.8), ('i2', np.array([.064, .026, .4825]), 1.6), ('p2', np.array([.064, -.040, .4825]), .9)], look=[.03, 0, .50], keep=1.2, wrist=(.8, 1.4), reach=True, tries=10)
if go('m_press'): finger('m_press', 'm_hold', f5(), 't', done['m_hold']['q'][:5], [('t3', np.array([.0235, .0130, .4835]), 2.4)], soft=.0012, keep=.3)
# ---- the clacker, in the left hand (solved as a right hand in the mirror): body in the palm, lever under the fingers
CL = ['clacker_main', 'clacker_lev']; cl = lambda k: sd('cl'+k, ['clacker_main', 'clacker_'+k], (-.14, -.12, -.14), (.14, .10, .16), h=.0012, mirror=True)
if go('c_hold'): R0 = frame((1, .02, -.10), (.05, 1, .05)); hold('c_hold', cl('lev'), CL, R0, seat(R0, 'mid', (.002, .0165, .006)), F((30, 4, 6, 14, 18), (5, 46, 66, 34), (1, 50, 68, 36), (-1, 54, 70, 36), (-4, 58, 70, 36)), {'mid': 0, 'thenar': (0, .7), 'pads': (0, .6), 'i3': 0, 'i2': (0, .5), 'm3': 0, 'm2': (0, .5), 'r3': 0, 'r2': (0, .5), 'p3': 0, 't3': (1, .7), 't2': (2, .4)}, [('t3', np.array([.006, .021, -.040]), .7), ('m3', np.array([.004, -.036, .012]), .6)], left=True, look=[0, 0, 0], keep=1.2, reach=True, tries=6)
if go('c_sq'): q = np.array(done['c_hold']['q']); finger('c_sq', 'c_hold', cl('levq'), 'imrp', q[5:]+np.array([0, 5, 8, 5]*4), [], {'i3': 0, 'm3': 0, 'r3': 0, 'p3': 0, 'i2': (0, .5), 'm2': (0, .5), 'r2': (0, .5)}, left=True, keep=.5)
save(done, OUT)
