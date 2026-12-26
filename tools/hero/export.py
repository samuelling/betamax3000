"""Into the game: public/a/hero.json (the man in five levels, what his hands can hold), and his pictures: man_n, face_b, face_n, camo.        usage: export.py"""
import sys, bpy, json, subprocess; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import soft as SF, figure as FG, gather as GA
from PIL import Image; OUT = '/home/claude/betamax3000/public/a/'
def camo(n=512, seed=5):
    """three fields that repeat, each spread evenly from 0 to 1: a slow change of tone, patches, and twigs. The shader cuts shapes out of them, so their edges stay sharp however close you come"""
    g = np.random.default_rng(seed); fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n); o = []
    def band(cx, cy, sharp=1.): return np.fft.ifft2(np.fft.fft2(g.normal(size=(n, n))) * np.exp(-((fx / cx) ** 2 + (fy / cy) ** 2) ** sharp) * (1 - np.exp(-((fx / cx) ** 2 + (fy / cy) ** 2) * 9))).real
    s = lambda a: a / a.std(); f = [s(band(2.6, 4.0)) + .10 * s(band(16, 26)), s(band(4.2, 8.0)) + .22 * s(band(13, 22)) + .09 * s(band(40, 60)), s(band(6.5, 19.)) + .20 * s(band(24, 44)) + .06 * s(band(60, 80))]
    for a in f: r = np.empty(n * n); r[np.argsort(a.ravel())] = np.linspace(0, 1, n * n); o.append(r.reshape(n, n))
    return np.stack(o, -1)
def hands():
    """what the fingers do, as turns and shifts of his own (not the hand's) space, right hand then left: [15 bones x 12 numbers] x 2 for each pose"""
    gr = json.load(open('/home/claude/betamax3000/src/grips.json')); fi = np.array(FG.FI['q'], float); q = lambda k: np.array(gr[k]['q'], float); loose = np.array([20, -10, 6, 16, 14, 4, 20, 26, 14, 0, 26, 32, 17, -3, 30, 36, 19, -7, 33, 40, 21], float); flat = np.array([34, -6, 2, 6, 4, 9, 4, 6, 3, 2, 5, 7, 3, -4, 6, 8, 4, -11, 8, 9, 4], float)
    P = dict(loose=loose, safe=q('m7_safe'), trig=q('m7_trig'), fore=fi, pole=q('c_pole'), fist=q('m_hold'), flat=flat); o = []
    for n, a in P.items():
        R, T_ = FG.fingers(a); h = []
        for s in 'RL':
            Rf, c, m = SF.handframe(s); L = S @ Rf @ np.diag([m, 1., 1.]); t = S @ c + [0, LIFT, 0]
            for b in GA.FING: j = FG.HB.index(b); R2 = L @ R[j] @ L.T; t2 = L @ T_[j] + t - R2 @ t; h.append(np.c_[R2, t2].reshape(-1).round(5).tolist())
        o.append(h)
    return list(P), o
def wrists():
    """for src/grasp.js: where each hand's bone is on each rifle"""
    fr = lambda s: S @ SF.handframe(s)[0]; inv = lambda a: (a[0].T, -a[0].T @ a[1]); mul = lambda a, b: (a[0] @ b[0], a[0] @ b[1] + a[1]); H = [(np.array(a), np.array(b)) for a, b in FG.HELD]; n = FG.GR['m7_safe']; D = mul(H[0], (np.array(n['R']), np.array(n['t']))); held, fore = [], []; M_ = np.diag([-1., 1, 1])
    for t in (0, 1): X = mul(inv(H[t]), D); b = (X[0] @ fr('R').T, X[1]); held.append(inv(b)); f = [FG.FI[('spear', 'bull')[t] + k] for k in ('_aim', '_car')]; fore.append([(M_ @ np.array(a['R']) @ M_ @ M_ @ M_ @ (fr('L')).T if False else (M_ @ np.array(a['R']) @ M_) @ fr('L').T, M_ @ np.array(a['t'])) for a in f])
    return held, fore
if __name__ == '__main__':
    z = np.load(W + '/lods.npz'); d = '/tmp/pt/hero.'; G = lambda V: V @ S + [0, LIFT, 0]; w = np.where(z['Wt'] < .014, 0, z['Wt']); w = np.round(w / w.sum(1, keepdims=True) * 255).astype(int); w[:, 0] += 255 - w.sum(1); J = np.where(w > 0, z['J'], 0)
    for k, a, t in (('V', G(z['V']), np.float32), ('N', z['N'] @ S, np.float32), ('U', z['uv'], np.float32), ('J', J, np.uint8), ('W', w, np.uint8), ('M', np.c_[z['mat'], z['g'], np.round(np.clip(z['ao'], 0, 1) * 255), np.round(np.clip(z['wear'], 0, 1) * 255)], np.uint8)): np.ascontiguousarray(a, t).tofile(d + k)
    n = 0
    while f'L{n}' in z.files: np.ascontiguousarray(z[f'L{n}'], np.uint32).tofile(f'{d}L{n}'); n += 1
    names, poses = hands(); held, fore = wrists(); json.dump(dict(lods=n, groups=GA.GROUPS, mats=MATS, poses=names, hands=poses, cloth=float(np.load(W + '/cloth.npz')['k'])), open(d + 'json', 'w')); num = lambda v: ('%.5f' % v).rstrip('0').rstrip('.').replace('0.', '.', 1) if abs(v) < 1 else '%g' % round(v, 5); m3 = lambda R: '[' + ', '.join('[' + ', '.join(num(v) for v in r) + ']' for r in R) + ']'; v3 = lambda t: '[' + ', '.join(num(v) for v in t) + ']'
    print('HELD = [' + ', '.join('{ R: %s, o: %s }' % (m3(R), v3(t)) for R, t in held) + ']'); print('FORE = [' + ', '.join('[' + ', '.join('{ R: %s, t: %s }' % (m3(R), v3(t)) for R, t in f) + ']' for f in fore) + ']'); print(subprocess.run(['node', 'tools/hero/pack.mjs', d, OUT + 'hero.json'], cwd='/home/claude/betamax3000', capture_output=True, text=True))
    sv = lambda im, f, q=92: im.save(OUT + 't/' + f, quality=q, subsampling=0, optimize=True, progressive=True); sv(Image.open(W + '/man_n.png'), 'man_n.jpg', 90); sv(Image.open(W + '/face_c.png'), 'face_b.jpg', 90); sv(Image.open(W + '/face_n.png'), 'face_n.jpg', 90); sv(Image.fromarray(np.round(camo() * 255).astype(np.uint8)), 'camo.jpg', 92); import os; print({f: os.path.getsize(OUT + 't/' + f) // 1000 for f in ('man_n.jpg', 'face_b.jpg', 'face_n.jpg', 'camo.jpg')}, 'KB')
