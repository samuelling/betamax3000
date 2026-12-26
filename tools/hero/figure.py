"""The whole man, in a pose out of the game and with his rifle, for a look at him. usage: figure.py out.jpg pose team head groups…"""
import sys, bpy, os, json; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import shapes as SH, kit as KT, head as HD, soft as SF, look
GR = json.load(open('/home/claude/betamax3000/src/grips.json')); FI = json.load(open('/home/claude/betamax3000/tools/forge/fist.json')); RIG = SF.RIG; HB = RIG['bones']; J = {k: np.array(v) for k, v in RIG['rest'].items()}; FX = {k: np.array(v) for k, v in RIG['flex'].items()}; SP = {k: np.array(v) for k, v in RIG['spread'].items()}
to_game = lambda V: V @ S + [0, LIFT, 0]; PG = to_game(PIV)
HELD = [([[.87099, -.48116, -.09934], [.46769, .75005, .46765], [-.1505, -.45378, .87831]], [-.02636, -.08579, -.18553]), ([[.86689, -.46739, -.17332], [.47751, .67879, .55788], [-.1431, -.56638, .81162]], [-.02241, -.0686, -.11087])]
def fingers(q):
    """a hand's 21 angles -> turn and shift of its 19 bones, in its own space"""
    R = np.repeat(np.eye(3)[None], 19, 0); T_ = np.zeros((19, 3)); I = {b: i for i, b in enumerate(HB)}
    def put(n, r, p): j = J[n]; i = I[n]; R[i] = R[p] @ r; T_[i] = R[p] @ (j - r @ j) + T_[p]
    d = nz(J['t2'] - J['t1']); put('t1', rot(SP['t1'], q[0]) @ rot(d, q[1]) @ rot(FX['t1'], q[2]), 3); put('t2', rot(FX['t2'], q[3]), 4); put('t3', rot(FX['t3'], q[4]), 5)
    for k, f in enumerate('imrp'): a = q[5 + 4 * k:9 + 4 * k]; put(f + '1', rot(SP[f + '1'], a[0]) @ rot(FX[f + '1'], a[1]), 3); put(f + '2', rot(FX[f + '2'], a[2]), I[f + '1']); put(f + '3', rot(FX[f + '3'], a[3]), I[f + '2'])
    return R, T_
def arm(R, P, s, T_, Rh, pole=None):
    """bend one arm so that the wrist is at T_ and the hand turned as Rh (grasp.js)"""
    u, f, t, h = [ix[b + s] for b in ('ua', 'fa', 'tw', 'hd')]; A = P[u]; oE, oT, oH = PG[f] - PG[u], PG[t] - PG[f], PG[h] - PG[t]; l1, l2 = np.linalg.norm(oE), np.linalg.norm(PG[h] - PG[f]); D = T_ - A; d = np.linalg.norm(D); D /= d; d = min(d, (l1 + l2) * .995); T_ = A + D * d; a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); hh = np.sqrt(max(0, l1 * l1 - a * a)); e = (P[f] - A) if pole is None else np.asarray(pole, float); e = nz(e - D * D.dot(e)); E = A + D * a + e * hh
    R[u] = arc(R[u] @ oE, E - A) @ R[u]; r = arc(P[f] - A, E - A) @ R[f]; r = arc(r @ (PG[h] - PG[f]), T_ - E) @ r; ax = nz(oH); Q = r.T @ Rh; q = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]); w = 2 * np.arctan2(q.dot(ax) / 2, 1 + np.trace(Q)) if True else 0; w = np.degrees(w); R[f] = r @ rot(ax, w * .2); R[t] = r @ rot(ax, w * .62); R[h] = Rh; P[f] = E; P[t] = E + r @ oT; P[h] = T_; return w
def glove(s, lod=0):
    """the glove, straight on his straight arm: points, normals, faces, weights on 24 + 15 fingers"""
    g = json.load(open(W + '/guns.json'))['hands'][0]; V = np.array(g['P']).reshape(-1, 3); F = np.array(g['I']).reshape(-1, 3); w = np.zeros((len(V), 19)); Jn, We = np.array(g['J']).reshape(-1, 4), np.array(g['W']).reshape(-1, 4) / 255.
    for c in range(4): np.add.at(w, (np.arange(len(V)), Jn[:, c]), We[:, c])
    Rf, o, m = SF.handframe(s); return V, F, w / w.sum(1, keepdims=True), Rf, o, m, np.array(g['U']).reshape(-1, 2)
def pose(name, team, aim=False):
    a = np.array(json.load(open(T + '/poses.json'))[f'{name}/{team}']); R = np.array([quat2mat(q) for q in a[:, :4]]); P = a[:, 4:].copy(); H0 = [np.array(HELD[0][0]), np.array(HELD[0][1])]; H = [np.array(HELD[team][0]), np.array(HELD[team][1])]; Rg, tg = R[ix['hdR']] @ H[0], P[ix['hdR']] + R[ix['hdR']] @ H[1]; n = GR['m7_trig' if aim else 'm7_safe']; Rn, tn = np.array(n['R']), np.array(n['t']); RfR = S @ SF.handframe('R')[0]
    # the new hand seen from the old one on the first rifle; the same on the other
    inv = lambda a: (a[0].T, -a[0].T @ a[1]); mul = lambda a, b: (a[0] @ b[0], a[0] @ b[1] + a[1]); old0 = inv(H0); D = mul(inv(old0), (Rn, tn)); hand = mul(inv(H), D) if team else (Rn, tn); X = mul((Rg, tg), hand); out = {'gun': (Rg, tg), 'R': (X[0], X[1], np.array(n['q']))}; arm(R, P, 'R', X[1], X[0] @ RfR.T)
    f = FI[('spear' if team == 0 else 'bull') + ('_aim' if aim else '_car')]; M_ = np.diag([-1., 1, 1]); Rl, tl = M_ @ np.array(f['R']) @ M_, M_ @ np.array(f['t']); Y = mul((Rg, tg), (Rl, tl)); RfL = S @ SF.handframe('L')[0]; arm(R, P, 'L', Y[1], Y[0] @ RfL.T, np.array(P[ix['faL']] - P[ix['uaL']]) + [-.05, -.25, .03]); out['L'] = (Y[0] @ M_, Y[1], np.array(FI['q'])); return R, P, out
def bend(V, w, R, P): R2, P2, piv = list(R), list(P), list(PG); [(R2.append(R[ix[a]] @ halfway(R[ix[a]].T @ R[ix[b]])), P2.append(P[ix[b]]), piv.append(PG[ix[b]])) for n, a, b in HALF]; return skin(to_game(V), w, np.array(R2), np.array(P2), np.array(piv))
hexc = lambda h: (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.) ** 2.2
TEAM = [{CLOTH: ('#6d7a84', '#4a5660', '#8b979e', '#2d343b'), NYLON: '#3f4a53', WEB: '#4d5963', SHELL: '#48545e', KNIT: '#39444e', BOOT: '#4b433a', BAND: '#39699b', GLOVE: '#2b3036', LOOP: '#39434b', STITCH: '#5f6c76', FLAG: '#8497a8', BRASS: '#8c7340'}, {CLOTH: ('#a5916b', '#7d6a49', '#c2b08c', '#584934'), NYLON: '#8a7552', WEB: '#9a855f', SHELL: '#8f7b58', KNIT: '#7a6a4b', BOOT: '#96774f', BAND: '#c9662c', GLOVE: '#6b5a3f', LOOP: '#7b6847', STITCH: '#b7a278', FLAG: '#9a3f33', BRASS: '#8c7340'}]
def paint(mat, V, uv, team):
    C = np.zeros((len(mat), 3)); t = TEAM[team]
    for m in np.unique(mat):
        s = mat == m; c = t.get(m); q = V[s]
        if m in (CLOTH, CAMO): g = np.random.default_rng(8); no = lambda f, k: sum(np.sin(q @ (g.normal(size=3) * f * [1, .6, 1]) + g.random() * 6) for _ in range(k)) / k ** .5; a = [hexc(x) for x in t[CLOTH]]; c = np.repeat(a[0][None], len(q), 0); c[no(22, 5) > .35] = a[1]; c[no(34, 5) > .75] = a[2]; c[no(46, 5) > 1.05] = a[3]; C[s] = c
        else: C[s] = hexc(c) if c else KT.COL.get(m, (.3, .5, .3))
    return C
def figure(name, team, man, groups, aim=False):
    k = KT.build(1.); h = HD.build(1.); so = SF.build(1.); R, P, H = pose(name, team, aim); out = []
    for a in k.parts + h.parts + so:
        if a['group'] in groups or a['group'] == 'body': p = a['p']; out.append((bend(p['V'], split(a['W']), R, P), p['F'], (.5,) * 3, dict(colors=paint(np.asarray(p['mat']), p['V'], p['uv'], team), rough=.8)))
    out.append((bend(k.S, split(k.sw), R, P), k.SF, (.5,) * 3, dict(colors=paint(np.full(len(k.S), CLOTH), k.sb, None, team), rough=.9)))
    for i, (V, F, c, o) in enumerate(HD.face(h, man)): w = np.zeros((len(V), 24)); w[:, ix['head']] = 1; w = HD.Head.neck(None, V) if i == 0 else w; out.append((bend(V, split(w), R, P), F, c, o))
    for s in 'LR': V, F, w, *_ = glove(s); Rh, th, q = H[s]; A, T_ = fingers(q); b = sum(w[:, j:j + 1] * (V @ A[j].T + T_[j]) for j in range(3, 19)) + w[:, 0:3].sum(1, keepdims=True) * V; out.append((b @ Rh.T + th, F[:, ::-1] if s == 'L' else F, hexc(TEAM[team][GLOVE]), dict(rough=.8)))
    Rg, tg = H['gun']
    for p in json.load(open(W + '/guns.json'))['bullpup_w' if team else 'spear_w']: V = np.array(p['P']).reshape(-1, 3); c = p['c'] or [.05] * 3; out.append((V @ Rg.T + tg, np.array(p['I']).reshape(-1, 3), tuple(c[:3]), dict(rough=.45)))
    return [(V @ S, F, *r) for V, F, *r in out]
if __name__ == '__main__':
    sh = lambda t, m, g, n='idle@0.5', a=False: figure(n, t, m, g, a); from PIL import Image; ims = []
    for i, (th, v) in enumerate(((sh(0, 0, ('helmet', 'glasses', 'gaiter_dn')), ((0, 1.02, .05), 24, 4, 3.3)), (sh(1, 2, ('helmet', 'gaiter_up', 'goggles', 'nvg'), 'aim@0.5', True), ((0, .98, .05), -32, 4, 3.3)), (sh(1, 1, ('helmet', 'gaiter_dn', 'glasses')), ((0, 1.45, .10), -28, 3, 1.25)), (sh(0, 3, ('helmet', 'gaiter_dn', 'pack')), ((0, 1.02, .0), 158, 6, 3.3)))): look.shoot(f'/tmp/pt/fg{i}.jpg', th, [v], res=640, samples=36, ratio=1.45, lens=60); ims.append(Image.open(f'/tmp/pt/fg{i}.jpg'))
    w, h = ims[0].size; o = Image.new('RGB', (w * 4, h)); [o.paste(a, (i * w, 0)) for i, a in enumerate(ims)]; o.save('/tmp/pt/figure.jpg', quality=90)
