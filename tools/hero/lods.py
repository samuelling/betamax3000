"""Five men out of one: from everything down to a shape in the distance. Each level is one heap of triangles, sorted by what he may or may not wear.
        -> lods.npz (V N uv mat wear ao J Wt g, and L0.. as lists of triangles)       usage: lods.py"""
import sys, bpy; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from shapes import *; import bake as BK, gather as GA
ERR = [.0004, .0021, .0062, .0170, .0450]; 
if __name__ == '__main__':
    a, c, l = [dict(np.load(f'{W}/{f}.npz')) for f in ('man', 'cloth', 'suit_lods')]; n = len(a['V']); V, N, uv, ao, J, Wt = [np.concatenate([a[k], q]) for k, q in (('V', c['V']), ('N', l['N']), ('uv', c['uv']), ('ao', c['ao']), ('J', c['J']), ('Wt', c['Wt']))]; m = len(c['V']); mat = np.r_[a['mat'], np.full(m, CLOTH)]; wear = np.r_[a['wear'], np.zeros(m)]; g = np.r_[a['g'], np.zeros(m, int)]
    # which pieces belong together is known by how they hang together: gloves, heads and all the rest are thinned each in their own way
    T_ = a['T']; gm, mm = a['g'][T_[:, 0]], a['mat'][T_[:, 0]]; hand = mm == GLOVE; head = gm >= 9; out = [[] for _ in ERR]; B4 = BK.bent(a['V'], a['J'], a['Wt'])
    def go(name, sel, err, wn, wu, wb, tgt=None, fl=('Prune',)):
        t = T_[sel]; u, inv = np.unique(t, return_inverse=True); t = inv.reshape(-1, 3); print(name, len(t)); A = np.c_[a['N'][u], a['uv'][u], B4[u]]; L = BK.thin(a['V'][u], t, [((tgt[i] if tgt else 0), e, *fl) for i, e in enumerate(err)], A, [wn] * 3 + [wu] * 2 + [wb] * 9); [out[i].append(u[x]) for i, x in enumerate(L)]; return [len(x) for x in L]
    tot = np.zeros(len(ERR), int); per = {}
    for k in range(len(GA.GROUPS)):
        s = (gm == k) & ~hand & ~head
        if s.any(): per[GA.GROUPS[k]] = go(GA.GROUPS[k], s, ERR, .0022, .02, .5)
    per['gloves'] = go('gloves', hand, [.0005, .0016, .0045, .012, .030], .0040, .10, .5)
    for k in range(4): per['head%d' % k] = go('head%d' % k, gm == 9 + k, [.0002, .0011, .0040, .012, .030], .0040, .20, .3)
    sl = [l[f'L{i}'] for i in range(len(ERR))]; [out[i].append(x + n) for i, x in enumerate(sl)]; per['suit'] = [len(x) for x in sl]
    print({k: v for k, v in per.items()}); worn = ['body', 'helmet', 'glasses', 'gaiter_dn', 'gloves', 'head0', 'suit']; print('a dressed man:', [sum(per[k][i] for k in worn) for i in range(len(ERR))], 'everything:', [sum(len(x) for x in o) for o in out]); np.savez(W + '/lods.npz', V=V, N=N, uv=uv, ao=ao, J=J, Wt=Wt, mat=mat, wear=wear, g=g, **{f'L{i}': np.concatenate(o) for i, o in enumerate(out)})
