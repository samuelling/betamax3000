"""One bent left hand for every soldier. They have no finger bones, so a single shape has to fit both sides' rifles, each held in two ways:
in the shoulder (the M7's bare handguard clamped, thumb over the top; the bullpup's from below) and carried across the chest (from below, square
across). The finger bends and the four places are solved together: skin on the metal, not in it, fingertips up the far side, as photographed.
usage: clasp.py <work dir with rig.json, glove.npz> <geometry dir from dump.mjs> tools/forge/fist.json [tries]        then fist.py, then pack.mjs"""
import sys, os, json
DIR, GEO, OUT = sys.argv[1:4]; TRIES = int(sys.argv[4]) if len(sys.argv) > 4 else 16; sys.argv = ['hold', DIR, GEO, OUT+'.none', 'none']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hold import *
rg = np.random.default_rng(12); sub = np.sort(rg.choice(len(HP), 2600, replace=False)); SK, SKW = HP[sub], HW[sub]
M7, VHS = distance(['men_spear'], (-.14, -.16, -.42), (.17, .17, -.02), mirror=True), distance(['men_bull'], (-.14, -.16, -.36), (.17, .17, .02), mirror=True)
START = np.array([1, 9, -1, 0, 0] + [0, 34, 46, 28] + [-5, 37, 64, 40] + [-5, 65, 50, 29] + [-10, 76, 40, 25], float)
#         name        surface  fingers           back of hand     palm on             how firmly  thumb  where the fingertips should reach
HOLDS = [('spear_aim', M7, (.50, -.08, -.86), (-.72, -.68, -.05), (-.014, .020, -.150), 2., 1., (.017, .024)), ('spear_car', M7, (.92, .08, -.38), (.08, -1, 0), (-.010, .012, -.190), 3., .25, (.017, .030)),
         ('bull_aim', VHS, (.62, -.05, -.78), (-.35, -.93, -.05), (-.016, .002, -.150), 1., .5, (.024, .016)), ('bull_car', VHS, (.92, .08, -.38), (.08, -1, 0), (-.012, .000, -.165), 3., .25, (.025, .020))]
SEAT = [left(np.array(f)/np.linalg.norm(f), np.array(b)/np.linalg.norm(b), at, s) for _, s, f, b, at, *_ in HOLDS]
PADS = [f+k for f in 'imrp' for k in '23']; part = {'skin': (SK, SKW), **{k: (HP[reg[k]], HW[reg[k]]) for k in PADS+['t3']}, 'palm': (PALM, PW)}; ALL, ALLW = np.concatenate([v[0] for v in part.values()]), np.concatenate([v[1] for v in part.values()]); at_ = np.cumsum([0]+[len(v[0]) for v in part.values()]); SL = {k: slice(at_[i], at_[i+1]) for i, k in enumerate(part)}
QLO = np.array([-20, -45, -14, -8, -12]+[-14, -6, 0, 0]*4, float); QHI = np.array([40, 40, 40, 50, 60]+[14, 90, 100, 70]*4, float)
def unpack(v): return START+v[:21]*30, [(SEAT[i][0]@Ro.from_rotvec(v[24+6*i:27+6*i]).as_matrix(), SEAT[i][1]+v[21+6*i:24+6*i]*.03) for i in range(4)]
def misfit(v):
    q, P = unpack(v); X = pose(q, ALL, ALLW); r = []
    for i, (R, t) in enumerate(P):
        _, s, _, _, _, firm, th, (tx, ty) = HOLDS[i]; Y = X@R.T+t; d = s(Y); near = lambda k, n: np.sort(d[SL[k]])[:n].mean(); r.append(np.minimum(0, d[SL['skin']]+.0012)*220)
        r.append([(near(k, max(3, len(reg[k])//8))-.0008)*1000*(.22 if k[0] == 'i' else .30)*(1.5 if i == 0 and k[0] in 'rp' else 1) for k in PADS]); r.append([(near('palm', 60)-.0008)*700, (near('t3', 8)-.001)*250*th])
        for f in ('mrp' if i == 0 else 'imrp'): c = Y[SL[f+'3']].mean(0); r.append([max(0, ty-c[1])*120, max(0, tx+c[0])*120])
        r += [v[24+6*i:27+6*i]*8*firm, v[21+6*i:24+6*i]*[.3, .3, 4.]]
    a = q[5:].reshape(4, 4); r += [np.minimum(0, q-QLO)*.3, np.maximum(0, q-QHI)*.3, v[:21]*.35, ((a[1:, 1:]-a[:-1, 1:])*.02).ravel(), (a[1:, 0]-a[:-1, 0])*.05, (a[:, 3]-.62*a[:, 2])*.03]; return np.concatenate(r)       # neighbours bend alike
best = None
for n in range(TRIES):
    v0 = np.zeros(45) if n == 0 else np.r_[rg.normal(0, .12, 21), *[np.r_[rg.normal(0, .25, 3), rg.normal(0, .12, 3)] for _ in range(4)]]; o = least_squares(misfit, v0, loss='soft_l1', max_nfev=45); print('try', n, 'misfit', round(o.cost, 1), flush=True)
    if best is None or o.cost < best.cost: best = o
q, P = unpack(best.x); X = pose(q); res = {'q': q.round(2).tolist()}; print('bends', q.round().astype(int).tolist())
for (n, s, *_), (R, t) in zip(HOLDS, P):
    Y = X@R.T+t; d = s(Y); print(f'{n:10s} deepest {-d.min()*1000:.1f} mm, {(d < -.002).mean()*100:.1f}% of the skin inside; fingers', (-R[:, 2]*MXV).round(2), 'back', (R[:, 1]*MXV).round(2), 'wrist', (t*MXV).round(3), 'gaps mm', {k: round(float(np.sort(d[reg[k]])[:6].mean()*1000), 1) for k in PADS+['t3']}); res[n] = dict(R=R.round(5).tolist(), t=t.round(5).tolist())
if OUT != '-': open(OUT, 'w').write('{\n'+',\n'.join(f'"{k}": '+json.dumps(v, separators=(',', ':')) for k, v in res.items())+'\n}\n')
