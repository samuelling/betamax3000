"""The sounds of the climbing mission, made with the tools of tools/foley.py. usage: python3 tools/tower.py [name ...]   -> sounds/*.mp3"""
S = open('tools/foley.py').read(); exec(S[:S.index('# ---- the fifty')]); exec(S[S.index('def round_(x)'):S.index('def buzz(')].split('\nsave(')[0]); rs = np.random.default_rng(46); U = rs.uniform
# ---- the tower that puts itself back together: the bed of it grinding upwards (every stone the wrong way round), a slab slamming home, and wheat running back into the bins
def wheel(d, L):
    y = np.zeros(int(d*SR))
    for x, t, g in L: np.add.at(y, (int(t*SR)+np.arange(len(x))) % len(y), x*g)
    return y
if not ONLY or ONLY & {'tower_loop', 'dock', 'wheat_loop'}:
    RK, DB, GR, CO, EX, SC = [N(rec(f'impact_rock_{i}')) for i in range(4)], [N(rec(f'debris_{i}')) for i in range(4)], [N(rec(f'groan_{i}')) for i in range(3)], [N(rec(f'collapse_{i}')) for i in range(3)], [N(rec(f'explosion_small_{i}')) for i in range(4)], N(rec('scrape_hard')); d = 8.2; n = int(d*SR); pick = lambda l: l[rs.integers(len(l))]
    bed = circ(rs.normal(0, 1, n), 34, 150); y = N(bed*slow(n, .2, 1.4, .35))*.42+wheel(d, [(hp(rate(pick(CO), U(.62, .95)), 70)[::-1], U(0, d), U(.35, .55)) for _ in range(3)]+[(rate(pick(DB), U(.55, 1.05))[::-1], U(0, d), U(.12, .34)) for _ in range(15)]+[(rate(pick(RK), U(.38, .8))[::-1], U(0, d), U(.10, .30)) for _ in range(26)]+[(lp(rate(pick(GR), U(.5, .8)), 1500)[::-1], U(0, d), U(.10, .2)) for _ in range(3)]+[(bp(rate(SC, U(.4, .7)), 180, 2600)[::-1], U(0, d), U(.06, .14)) for _ in range(5)]); save('tower_loop', round_(sat(y, 1.7)), .8, 6)
    fade = lambda x, dc: x*np.exp(-np.arange(len(x))/SR/dc)
    for i in range(4):
        k = U(.9, 1.1); s = mix(1.3, (thump(.8, 104*k, 38, .12), 0, .50), (N(hit(.4, 150, 1500, .055)), 0, .75), (fade(N(rate(RK[i], .52*k)), .42), 0, 1.25), (fade(lp(N(rate(EX[i], .85*k)), 1900), .20), 0, .7), (hit(.09, 420, 3600, .020), 0, 1.0), (hit(.03, 1800, 7500, .005), .001, .5), (fade(N(rate(DB[i], .78)), .20), .015, .62), (ring(.5, [(118, .14, .7), (236, .10, .8), (411, .06, .6), (770, .03, .4)], .06), .002, .55)); y = room(sat(s, 2.6), .75, .34, 3400); save(f'dock_{i}', y*np.clip((2.0-np.arange(len(y))/SR)/.8, 0, 1)**1.3, .95)
    d = 4.4; n = int(d*SR); h = circ(rs.normal(0, 1, n), 1700, 8200); y = N(h*slow(n, 3, 22, .30)*slow(n, .4, 2, .25))*.8+wheel(d, [(hit(.012, U(1800, 3600), U(5200, 9500), U(.0012, .004)), U(0, d), U(.10, .5)) for _ in range(900)]); save('wheat_loop', round_(y), .6, 6)
