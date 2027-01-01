"""hands.py <ujipenchars2.txt> [writers]: real people's capitals and figures for the game's pen (src/lv/pen.js)    -> src/lv/scribes.js
The collection: UJI Pen Characters, version 2, by F. Prat, M. J. Castro, D. Llorens, A. Marzal and J. M. Vilar, UCI Machine Learning Repository, doi 10.24432/C5FG8S, CC BY 4.0.
Every sign is written twice by everybody. What comes out is 6 units high, rounded to a twentieth of one, thinned out, each point as the way from the one before it."""
import sys, re, json, numpy as np
S = []
for l in open(sys.argv[1], encoding='latin-1').read().split('\n'):
    if l.startswith('WORD'): q = l.split(); S.append([q[1], q[2], []])
    elif l.strip().startswith('POINTS'): p = [int(v) for v in l.split('#')[1].split()]; S[-1][2].append(np.array(list(zip(p[::2], p[1::2])), float))
D = {}
for c, w, st in S: D.setdefault(re.sub(r'-\d+$', '', w)[-3:], {}).setdefault(c, []).append(st)
def thin(p, e):
    if len(p) < 3: return p
    a, d, q = p[0], p[-1]-p[0], p-p[0]; L = np.hypot(*d); h = np.abs(d[0]*q[:, 1]-d[1]*q[:, 0])/L if L > 1e-6 else np.hypot(q[:, 0], q[:, 1]); i = int(h.argmax())
    return np.array([p[0], p[-1]]) if h[i] < e else np.vstack([thin(p[:i+1], e)[:-1], thin(p[i:], e)])
SIGNS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-.:?!',()"; ch = lambda v: chr(35+v+(1 if 35+v >= 92 else 0)); enc = lambda v: ch(int(v)+45)          # 91 signs from # to ~, without the backslash
def unhook(t):
    """without the little hook that is left where a pen comes down and where it goes up"""
    for _ in range(2):
        for k in (1, -1):
            q = t[::k]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
            if L[-1] < 1.6: continue
            i = int(np.searchsorted(L, .42)); j = int(np.searchsorted(L, 1.1)); a, b = q[i]-q[0], q[min(j, len(q)-1)]-q[i]; n = np.hypot(*a)*np.hypot(*b)
            if n < 1e-6 or (a@b)/n < .45: t = q[i:][::k]
    return t
def line(t):
    P = [np.round(t[0]*20).astype(int)]; z = ''.join(ch(int(v)) for v in (P[0][0] % 91, P[0][0]//91, (P[0][1]+60) % 91, (P[0][1]+60)//91)); cur = P[0]
    for q in t[1:]:
        q = np.round(q*20).astype(int); d = q-cur; n = int(np.ceil(np.abs(d).max()/45)) or 1
        for i in range(1, n+1): e = np.round(cur+d*i/n).astype(int)-P[-1]; z += enc(e[0])+enc(e[1]); P.append(P[-1]+e)
        cur = q
    return z
out = []
for w in (sys.argv[2:] or ['W11', 'W54', 'W35']):
    g = D[w]; hs = [np.concatenate(s)[:, 1] for c in 'HETMNUWK' for s in g[c]]; cap = np.median([np.ptp(h) for h in hs]); base = np.median([h.max() for h in hs]); H = {}
    for c in SIGNS:
        H[c] = []
        for s in g[c]:
            x0 = np.concatenate(s)[:, 0].min(); st = [(t-[x0, base-cap])/cap*6 for t in s]
            if c in '7Z' and len(st) > 1: st = [t for t in st if not (np.ptp(t[:, 0]) < 2.9 and np.ptp(t[:, 1]) < 1 and t[:, 1].mean() > 1.6)] or st             # nobody in Massachusetts puts a bar through a seven
            if c.isalnum() and c not in 'JQ': y = np.concatenate(st)[:, 1]; a, b = y.min(), y.max(); a1, b1 = a*.4, 6+(b-6)*.4; st = [np.stack([t[:, 0], a1+(t[:, 1]-a)*(b1-a1)/(b-a)], 1) for t in st]          # they wrote them one to a box; on a line people keep to it better than that
            o = []
            for t in st:
                if len(t) > 2: u = t.copy(); u[1:-1] = t[:-2]*.25+t[1:-1]*.5+t[2:]*.25; t = u
                o.append(line(thin(unhook(t) if len(t) > 5 else t, .055)))
            H[c].append([round(float(np.ptp(np.concatenate(st)[:, 0])), 2), ' '.join(o)])
    out.append(H)
js = "// Three people's capitals and figures, two of each, as the pen went: from the UJI Pen Characters collection, version 2 (F. Prat, M. J. Castro, D. Llorens, A. Marzal, J. M. Vilar; UCI Machine Learning Repository, CC BY 4.0), thinned out and scaled. Read by pen.js, written by tools/hands.py.\nexport const HANDS = "+json.dumps(out, separators=(',', ':'), ensure_ascii=False)+";\n"
open('src/lv/scribes.js', 'w').write(js); print(len(js), 'characters')
