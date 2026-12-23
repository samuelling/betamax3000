"""Closes the soldiers' left hand. They were made with an open one; here every finger is unbent and bent again until it goes round a bare
handguard (tools/forge/fist.json, from clasp.py). Run once, on the soldier with the open hand (assets/models/trooper_cape.glb of commit 4125a3c).
usage: fist.py <makehuman data dir> <body.npz from trooper_body.py> <in.glb> <out.glb> [fist.json]        prints the wrist's places for src/grasp.js"""
import sys, os, json, struct, math, numpy as np
from scipy.spatial import cKDTree
MH, BODY, IN, OUT = sys.argv[1:5]; ROOT = os.path.dirname(os.path.abspath(__file__))+'/../../'; rig = json.load(open(ROOT+'forge/rig.json')); hold = json.load(open(sys.argv[5] if len(sys.argv) > 5 else ROOT+'tools/forge/fist.json')); LIFT = .0240
OPEN = {1: (6, 16, 18), 2: (48, 46, 26), 3: (54, 50, 28), 4: (56, 52, 28), 5: (56, 54, 28)}      # how far trooper_body.py had bent each finger of that hand
B = rig['bones']; IX = {b: i for i, b in enumerate(B)}; J = {k: np.array(v) for k, v in rig['rest'].items()}; FX = {k: np.array(v) for k, v in rig['flex'].items()}; SP = {k: np.array(v) for k, v in rig['spread'].items()}
def rod(a, t): t = np.radians(t); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+math.sin(t)*k+(1-math.cos(t))*k@k
def bones(q):
    R = np.repeat(np.eye(3)[None], 19, 0); T = np.zeros((19, 3))
    def put(n, r, p): j = J[n]; i = IX[n]; R[i] = R[p] @ r; T[i] = R[p] @ (j - r @ j) + T[p]
    d = J['t2']-J['t1']; d = d/np.linalg.norm(d); put('t1', rod(SP['t1'], q[0]) @ rod(d, q[1]) @ rod(FX['t1'], q[2]), 3); put('t2', rod(FX['t2'], q[3]), IX['t1']); put('t3', rod(FX['t3'], q[4]), IX['t2'])
    for k, f in enumerate('imrp'): a = q[5+4*k:9+4*k]; put(f+'1', rod(SP[f+'1'], a[0]) @ rod(FX[f+'1'], a[1]), 3); put(f+'2', rod(FX[f+'2'], a[2]), IX[f+'1']); put(f+'3', rod(FX[f+'3'], a[3]), IX[f+'2'])
    return R, T
# the body, straight-fingered (V0) and as it was made (V), its finger joints, and the turns that took one to the other
b_ = np.load(BODY); sk = json.load(open(MH+'/rigs/default.mhskel')); MW = json.load(open(MH+'/rigs/default_weights.mhw'))['weights']; V0 = b_['V0']; jv = {k: V0[v].mean(0) for k, v in sk['joints'].items()}; jt = lambda n, e='head': jv[sk['bones'][n][e]]; unit = lambda v: v/np.linalg.norm(v)
wr_, k2, k5 = jt('wrist.L'), jt('finger2-1.L'), jt('finger5-1.L'); across = k2-k5; palm = unit(np.cross((k2+k5)/2-wr_, across)); palm = -palm if (jt('finger1-3.L', 'tail')-wr_) @ palm < 0 else palm; M4 = {}
for f in range(1, 6):
    m = np.eye(4)
    for k in (1, 2, 3): n = f'finger{f}-{k}'; p = jt(n+'.L'); d = jt(n+'.L', 'tail')-p; Q = np.eye(4); Q[:3, :3] = rod(unit(np.cross(d, unit(across)*-.55+palm*.8) if f == 1 else np.cross(d, palm)), OPEN[f][k-1]); Q[:3, 3] = p-Q[:3, :3] @ p; m = m @ Q; M4[n] = m
# the player's hand space <-> the soldier's body (his left hand is the right one in a mirror)
mh = np.array([jt(f'finger{k}-{j}.R') for k in range(1, 6) for j in (1, 2, 3)]); fp = np.array([J[f+str(j)] for f in 'timrp' for j in (1, 2, 3)]); a, c = mh.mean(0), fp.mean(0); U, _, Vt = np.linalg.svd((mh-a).T@(fp-c)); X = (U@np.diag([1, 1, np.sign(np.linalg.det(U@Vt))])@Vt).T       # fp = X (body - a) + c
M_ = np.array([-1., 1, 1]); to_fp = lambda p: (p*M_-a)@X.T+c; from_fp = lambda p: ((p-c)@X+a)*M_; vec_fp = lambda n: (n*M_)@X.T; vec_body = lambda n: (n@X)*M_
# finger weights on the posed body, sampled finely
FB = [f'finger{k}-{j}' for k in range(1, 6) for j in (1, 2, 3)]; nV = len(V0); W = np.zeros((nV, 16)); own = np.zeros(nV)
for n, ws in MW.items():
    if not n.endswith('.L'): continue
    b = n[:-2]; i = np.array([int(w[0]) for w in ws]); w = np.array([w[1] for w in ws]); k = FB.index(b) if b in FB else 15; W[i, k] += w
    if b in FB or b.startswith(('wrist', 'metacarpal')): own[i] += w
F = b_['F'][b_['G'] == 'body']; F = F[own[F].mean(1) > .3]; T3 = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); T3 = T3[(T3[:, 0] != T3[:, 1]) & (T3[:, 1] != T3[:, 2]) & (T3[:, 0] != T3[:, 2])]; P2 = b_['V']; n = 7; uv = np.array([(i/n, j/n) for i in range(n+1) for j in range(n+1-i)]); bc = np.c_[1-uv.sum(1), uv]
S = np.einsum('kc,tcd->tkd', bc, P2[T3]).reshape(-1, 3); Sw = np.einsum('kc,tcd->tkd', bc, W[T3]).reshape(-1, 16); nr = np.cross(P2[T3[:, 1]]-P2[T3[:, 0]], P2[T3[:, 2]]-P2[T3[:, 0]]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12); Sn = np.repeat(nr, len(bc), 0); tree = cKDTree(S)
Mo = np.array([M4[b] for b in FB]+[np.eye(4)])
raw = bytearray(open(IN, 'rb').read()); jl = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20+jl]); b0 = 20+jl+8
def arr(i):
    ac = j['accessors'][i]; bv = j['bufferViews'][ac['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4'}[ac['componentType']]; nc = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[ac['type']]; o = b0+bv.get('byteOffset', 0)+ac.get('byteOffset', 0); return np.frombuffer(raw, '<'+t, ac['count']*nc, o).reshape(-1, nc), o
names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; hd = names.index('hdL'); at = j['meshes'][0]['primitives'][0]['attributes']; assert j['meshes'][0]['name'] == 'base'
(P, oP), (N, oN), (Jn, _), (We, _) = arr(at['POSITION']), arr(at['NORMAL']), arr(at['JOINTS_0']), arr(at['WEIGHTS_0']); idx = arr(j['meshes'][0]['primitives'][0]['indices'])[0].ravel().reshape(-1, 3).astype(int); hw = np.where(Jn == hd, We, 0).sum(1); sel = np.nonzero(hw > .02)[0]
pb = P[sel].astype(float)*[-1, 1, -1]-[0, LIFT, 0]; nb = N[sel].astype(float)*[-1, 1, -1]
d, q = tree.query(pb, k=60); sc = d+.004*np.maximum(0, .3-np.einsum('nkd,nd->nk', Sn[q], nb)); best = q[np.arange(len(q)), sc.argmin(1)]; w = Sw[best]/np.maximum(Sw[best].sum(1, keepdims=True), 1e-9); print('verts', len(sel), 'offset mm', np.percentile(sc.min(1)*1000, [5, 50, 95, 100]).round(2))
# even the weights out over the welded skin
key = np.round(P[sel], 5); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); mp = np.full(len(P), -1); mp[sel] = inv; t = mp[idx]; t = t[(t >= 0).all(1)]; uw = np.zeros((len(u), 16)); cnt = np.zeros(len(u)); np.add.at(uw, inv, w); np.add.at(cnt, inv, 1); uw /= cnt[:, None]
from scipy.sparse import csr_matrix
e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.unique(np.concatenate([e, e[:, ::-1]]), axis=0); A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u))); dg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
for _ in range(6): uw = uw+.5*((A@uw)/dg[:, None]-uw)
w = uw[inv]; w /= w.sum(1, keepdims=True)
Mi = np.einsum('nb,bij->nij', w, Mo); Mi = np.linalg.inv(Mi); p0 = np.einsum('nij,nj->ni', Mi, np.c_[pb, np.ones(len(pb))])[:, :3]; n0 = np.einsum('nji,nj->ni', np.linalg.inv(Mi)[:, :3, :3], nb)
R, T = bones(np.array(hold['q'])); f0 = to_fp(p0); g0 = vec_fp(n0); bi = [4+i for i in range(15)]+[3]; f1 = sum(w[:, k:k+1]*(f0@R[b].T+T[b]) for k, b in enumerate(bi)); g1 = sum(w[:, k:k+1]*(g0@R[b].T) for k, b in enumerate(bi)); p1 = (from_fp(f1)+[0, LIFT, 0])*[-1, 1, -1]; n1 = vec_body(g1)*[-1, 1, -1]; n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
k = np.clip((hw[sel]-.02)/.5, 0, 1)[:, None]; Pn = P.copy(); Nn = N.copy(); Pn[sel] = P[sel]*(1-k)+p1*k; Nn[sel] = N[sel]*(1-k)+n1*k; print('moved mm', np.percentile(np.linalg.norm(Pn[sel]-P[sel], axis=1)*1000, [5, 50, 95, 100]).round(1))
raw[oP:oP+Pn.nbytes] = Pn.astype('<f4').tobytes(); raw[oN:oN+Nn.nbytes] = Nn.astype('<f4').tobytes(); ac = j['accessors'][at['POSITION']]; ac['min'] = Pn.min(0).tolist(); ac['max'] = Pn.max(0).tolist()
s = json.dumps(j, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); body = bytes(raw[20+jl:]); o = struct.pack('<III', 0x46546C67, 2, 20+len(s)+len(body))+struct.pack('<II', len(s), 0x4E4F534A)+s+body; open(OUT, 'wb').write(o)
# where that hand goes on each rifle, in the shoulder and carried: wrist and turn of the bone, in the gun's own axes
C = np.diag([-1., 1, -1])@np.diag(M_)@X.T; num = lambda v: ('%.5f' % v).rstrip('0').rstrip('.').replace('0.', '.', 1) if abs(v) < 1 else '%g' % round(v, 5); out = lambda h: '{ R: ['+', '.join('['+', '.join(num(v) for v in r)+']' for r in np.diag(M_)@np.array(h['R'])@C.T)+'], t: ['+', '.join(num(v) for v in np.array(h['t'])*M_)+'] }'
print('const FORE = [['+'], ['.join(', '.join(out(hold[g+'_'+k]) for k in ('aim', 'car')) for g in ('spear', 'bull'))+']];')
