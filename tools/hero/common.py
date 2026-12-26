"""The man himself, shared by every step that makes him (tools/hero/*.py).
Everything is in metres, +Y up, +Z the way he looks, +X his left. The game turns him round to -Z when he is packed.
Bones are the game's 24, then 12 helpers that stand half-way between two others and keep the joints from caving in."""
import json, os, numpy as np
W = os.environ.get('HERO', '/home/claude/trooper/hero'); T = '/home/claude/trooper'; os.makedirs(W, exist_ok=True)
S = np.diag([-1., 1., -1.]); LIFT = .0240
B = ['pelvis', 'spine1', 'spine2', 'chest', 'neck', 'head', 'claL', 'uaL', 'faL', 'twL', 'hdL', 'claR', 'uaR', 'faR', 'twR', 'hdR', 'thL', 'shL', 'ftL', 'toL', 'thR', 'shR', 'ftR', 'toR']; ix = {b: i for i, b in enumerate(B)}
PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 9, 3, 11, 12, 13, 14, 0, 16, 17, 18, 0, 20, 21, 22]
# helper: [name, the bone above, the bone below]
HALF = [(n + s, a if a in ix else a + s, b + s) for s in 'LR' for n, a, b in (('dl', 'cla', 'ua'), ('el', 'ua', 'fa'), ('wr', 'tw', 'hd'), ('hp', 'pelvis', 'th'), ('kn', 'th', 'sh'), ('an', 'sh', 'ft'))]
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def rot(a, deg):
    a = nz(np.asarray(a, float)); t = np.radians(deg); c, s = np.cos(t), np.sin(t); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def arc(a, b):
    a, b = nz(np.asarray(a, float)), nz(np.asarray(b, float)); c = np.cross(a, b); l = np.linalg.norm(c)
    return np.eye(3) if l < 1e-9 else rot(c, np.degrees(np.arctan2(l, a.dot(b))))
def quat2mat(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def halfway(R):
    """half of a turn"""
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_rotvec(Ro.from_matrix(R).as_rotvec() * .5).as_matrix()
body = np.load(T + '/body.npz', allow_pickle=True); PIV = body['piv']
def fk(D, root=(0, 0, 0), tw={}):
    """D: bone -> where it points (to its child). The rest hangs on rigidly. tw: bone -> degrees about itself. -> R[24], P[24] of the bones"""
    kid = {'spine1': 'spine2', 'spine2': 'chest', 'chest': 'neck', 'neck': 'head', 'ua': 'fa', 'fa': 'hd', 'th': 'sh', 'sh': 'ft', 'ft': 'to', 'cla': 'ua'}
    R = np.repeat(np.eye(3)[None], 24, 0); P = PIV.copy() + np.asarray(root, float)
    for j in range(24):
        p = PAR[j]; b = B[j]; s = b[-1] if b[-1] in 'LR' and b[:-1] in ('cla', 'ua', 'fa', 'tw', 'hd', 'th', 'sh', 'ft', 'to') else ''; n = b[:-1] if s else b
        if p >= 0: R[j] = R[p]; P[j] = P[p] + R[p] @ (PIV[j] - PIV[p])
        if b in D:
            k = kid[n]; k = ix[k + s] if k + s in ix else ix[k]; r = PIV[k] - PIV[j]; R[j] = arc(R[j] @ r, D[b]) @ R[j]
        if b in tw:
            k = {'fa': 'tw', 'tw': 'hd', 'hd': None}.get(n); a = R[p] @ nz(PIV[ix['hd' + s]] - PIV[ix['tw' + s]]); R[j] = rot(a, tw[b]) @ R[j]
    return R, P
def pose_of(name):
    """a pose taken out of the game (T/poses.json), in this frame"""
    a = np.array(json.load(open(T + '/poses.json'))[name]); R = np.array([S @ quat2mat(q) @ S for q in a[:, :4]]); return R, a[:, 4:] @ S - [0, LIFT, 0]
def helpers(R, P):
    """add the bones that stand half-way"""
    R2, P2, piv = list(R), list(P), list(PIV)
    for n, a, b in HALF: i, j = ix[a], ix[b]; R2.append(R[i] @ halfway(R[i].T @ R[j])); P2.append(P[j]); piv.append(PIV[j])
    return np.array(R2), np.array(P2), np.array(piv)
def split(w):
    """weights on 24 bones -> on 36: what two neighbours share goes to the one between them"""
    o = np.zeros((len(w), 24 + len(HALF))); o[:, :24] = w
    for k, (n, a, b) in enumerate(HALF):
        i, j = ix[a], ix[b]; x, y = o[:, i].copy(), o[:, j].copy(); t = x + y; h = np.where(t > 1e-6, 4 * x * y / np.maximum(t, 1e-6), 0) * .92; f = np.where(t > 1e-6, x / np.maximum(t, 1e-6), 0); o[:, i] -= h * f; o[:, j] -= h * (1 - f); o[:, 24 + k] = h
    o = np.maximum(o, 0); return o / o.sum(1, keepdims=True)
def skin(V, w, R, P, piv=None, N=None):
    """bend. w: 24 or 36 wide"""
    if w.shape[1] > 24 and len(R) == 24: R, P, piv = helpers(R, P)
    if piv is None: piv = PIV
    o = np.zeros_like(V); n = np.zeros_like(V) if N is not None else None
    for j in range(w.shape[1]):
        m = w[:, j] > 1e-5
        if m.any():
            o[m] += w[m, j:j+1] * ((V[m] - piv[j]) @ R[j].T + P[j])
            if N is not None: n[m] += w[m, j:j+1] * (N[m] @ R[j].T)
    return o if N is None else (o, nz(n))
def unskin(V, w, R, P):
    """and straighten again: the way back, vertex by vertex"""
    piv = PIV
    if w.shape[1] > 24: R, P, piv = helpers(R, P)
    M = np.einsum('ij,jkl->ikl', w, R); t = np.einsum('ij,jk->ik', w, P - np.einsum('jkl,jl->jk', R, piv)); return np.einsum('ikl,il->ik', np.linalg.inv(M), V - t)
def normals(V, F):
    F = np.asarray(F); n = np.zeros_like(V); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if F.shape[1] == 4: f = f + np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])
    for c in range(F.shape[1]): np.add.at(n, F[:, c], f)
    return nz(n)
def smooth_w(w, F, n, k=.6):
    from scipy.sparse import csr_matrix
    F = np.asarray(F); m = F.shape[1]; E = np.concatenate([F[:, [i, (i + 1) % m]] for i in range(m)]); E = np.concatenate([E, E[:, ::-1]]); A = csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(w), len(w))); d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    for _ in range(n): w = (1 - k) * w + k * (A @ w) / d
    return w
