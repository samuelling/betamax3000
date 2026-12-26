"""A man's thumb. MakeHuman's hand is slender, and under a glove its thumb ended in a beak: 13 mm wide where a gloved thumb measures 24. This fills out the last
joint of the thumb and blunts the fingertips, mostly towards the nail and to the sides, so that the pads stay where the holds put them.
usage: flesh.py <hands.glb> <hand dir with rig.json, glove.npz>   (once: it marks what it has done)"""
import sys, json, struct, numpy as np
def fill(P, W, rig):
    """P: points of the glove in hand space, W: their weights per bone -> the same points, fuller"""
    B = rig['bones']; IX = {b: i for i, b in enumerate(B)}; v = lambda d: {k: np.array(x, float) for k, x in d.items()}; J, TL, FX, SP = v(rig['rest']), v(rig['tail']), v(rig['flex']), v(rig['spread']); O = P.astype(float).copy()
    #        along the finger (joints 1, 2, 3; 3 is the tip): how much wider, how much thicker, and how far the nail side is set off (mm)
    TH = np.array([[1.20, 1, 1, 0], [1.45, 1.05, 1.0, 0], [1.70, 1.15, 1.03, .3], [1.90, 1.27, 1.08, .8], [2.05, 1.46, 1.18, 1.2], [2.25, 1.70, 1.34, 1.6], [2.45, 1.72, 1.36, 1.6], [2.65, 1.70, 1.40, 1.3], [2.85, 1.88, 1.62, .9], [3.10, 2.05, 1.80, .5]])
    FI = np.array([[2.10, 1, 1, 0], [2.35, 1.05, 1.05, .1], [2.60, 1.15, 1.17, .2], [2.80, 1.36, 1.40, .2], [3.10, 1.60, 1.60, 0]])
    for f in 'timrp':
        T = TH if f == 't' else FI; p = [J[f+'1'], J[f+'2'], J[f+'3'], TL[f+'3']]; m = np.nonzero(W[:, [IX[f+k] for k in '123']].sum(1) > .02)[0]; w = np.clip(W[m][:, [IX[f+k] for k in '123']].sum(1), 0, 1); Q = P[m].astype(float); best = np.full(len(m), 9.); s = np.zeros(len(m)); foot = np.zeros((len(m), 3)); X = np.zeros((len(m), 3)); Y = np.zeros((len(m), 3)); D = np.zeros((len(m), 3))
        for k in range(3):
            a, b = p[k], p[k+1]; L = np.linalg.norm(b-a); d = (b-a)/L; t = (Q-a) @ d/L; c = np.clip(t, 0, 1 if k < 2 else 9); r = np.linalg.norm(Q-a-np.outer(c*L, d), axis=1); u = r < best-1e-9; best[u] = r[u]; s[u] = (k+c)[u]; foot[u] = (a+np.outer(c*L, d))[u]; X[u] = FX[f+str(k+1)]; Y[u] = SP[f+str(k+1)]; D[u] = d
        r = Q-foot; x, y, z = (r*X).sum(1), (r*Y).sum(1), (r*D).sum(1); kx, ky, up = (np.interp(s, T[:, 0], T[:, i], left=T[0, i]) for i in (1, 2, 3))
        # the middle of the section, slice by slice: it swells from there, not from the bone
        g = np.linspace(0, 3.1, 63); cx, lo = np.zeros(len(g)), np.zeros(len(g)); full = w > .9
        for i, a in enumerate(g):
            q = full & (np.abs(s-a) < .09)
            if q.sum() > 6: cx[i] = (x[q].max()+x[q].min())/2; lo[i] = y[q].min()
            else: cx[i], lo[i] = (cx[i-1], lo[i-1]) if i else (0, 0)
        cx, lo = np.interp(s, g, cx), np.interp(s, g, lo); y0 = lo+(-lo)*.12; nx = cx+(x-cx)*kx; ny = y0+(y-y0)*ky+up*.001*np.clip((y-lo)/.012, 0, 1); n = foot+X*nx[:, None]+Y*ny[:, None]+D*z[:, None]; O[m] = P[m]+(n-P[m])*w[:, None]
    return O
def normals(P, I):
    """smooth, across the seams of the texture"""
    key = np.unique(np.round(P*2e5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); t = I.reshape(-1, 3); a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; fn = np.cross(b-a, c-a); N = np.zeros((key.max()+1, 3))
    for i in range(3): np.add.at(N, key[t[:, i]], fn)
    return (N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12))[key]
if __name__ == '__main__':
    F, D = sys.argv[1:3]; rig = json.load(open(D+'/rig.json')); b = bytearray(open(F, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); o0 = 20+n+8
    if j['asset'].get('extras', {}).get('fleshed'): raise SystemExit('done already')
    def acc(i, t, c):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = o0+v.get('byteOffset', 0)+a.get('byteOffset', 0); assert v.get('byteStride') in (None, np.dtype(t).itemsize*c); return np.frombuffer(b, t, a['count']*c, o).reshape(-1, c), o
    p = j['meshes'][0]['primitives'][0]; at = p['attributes']; P, op = acc(at['POSITION'], '<f4', 3); N, on = acc(at['NORMAL'], '<f4', 3); JN, _ = acc(at['JOINTS_0'], '<u2', 4); WT, _ = acc(at['WEIGHTS_0'], '<f4', 4); I, _ = acc(p['indices'], '<u2', 1); W = np.zeros((len(P), len(rig['bones']))); [np.add.at(W, (np.arange(len(P)), JN[:, k]), WT[:, k]) for k in range(4)]
    Q = fill(P, W, rig).astype('<f4'); was = normals(P.astype(float), I.ravel()); new = normals(Q.astype(float), I.ravel()); M = N+(new-was); M = (M/np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)).astype('<f4'); print('moved', round(float(np.linalg.norm(Q-P, axis=1).max()*1000), 1), 'mm at most;', int((np.linalg.norm(Q-P, axis=1) > 1e-4).sum()), 'points; old normals off by', round(float(np.degrees(np.arccos(np.clip((was*N).sum(1), -1, 1))).mean()), 1), 'deg'); P2, N2 = Q.tobytes(), M.tobytes()
    b[op:op+len(P2)] = P2; b[on:on+len(N2)] = N2; a = j['accessors'][at['POSITION']]; a['min'], a['max'] = Q.min(0).tolist(), Q.max(0).tolist(); j['asset']['extras'] = {'fleshed': 1}; js = json.dumps(j, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); rest = bytes(b[20+n:]); open(F, 'wb').write(b[:4]+struct.pack('<II', 2, 12+8+len(js)+len(rest))+struct.pack('<I', len(js))+b[16:20]+js+rest)
    g = dict(np.load(D+'/glove.npz')); P = g['P'].astype(float); K = np.unique(np.round(P*2e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); q = fill(P[K[1]], g['W'][K[1]].astype(float), rig)[K[2].ravel()]; g['P'] = q.astype(g['P'].dtype); g['N'] = normals(q, np.arange(len(q))).astype(g['N'].dtype); np.savez(D+'/glove.npz', **g)
