"""What can be heard in a wood where nobody may hear you: python3 tools/night.py [name ...]  -> sounds/*.mp3"""
S_ = open('tools/foley.py').read(); exec(S_[:S_.index('# ---- the fifty')])
rs = np.random.default_rng(29); U = rs.uniform; nz = lambda d: rs.normal(0, 1, int(d*SR)); hit = lambda d, a, b, dc: bp(nz(d), a, b)*np.exp(-T(d)/dc)
env = lambda t, *p: np.interp(t, [a for a, _ in p], [b for _, b in p])
sweep = lambda d, f: np.sin(2*np.pi*np.cumsum(np.interp(T(d), [a for a, _ in f], [b for _, b in f]))/SR)
# the goggles: a catch, and a tube coming up to voltage, which the young can hear
t = T(.95); w = (sweep(.95, [(0, 900), (.18, 5200), (.45, 8900), (.95, 9300)])*.5+sweep(.95, [(0, 450), (.18, 2600), (.45, 4450), (.95, 4650)])*.35)*env(t, (0, 0), (.06, .2), (.30, .5), (.95, 0)); save('nv_on', mix(1.0, (hit(.03, 1200, 6500, .004), 0, .9), (ring(.12, [(1850, .014, .5), (3100, .010, .3)]), .002, .5), (hit(.02, 1800, 8000, .003), .085, .6), (w, .10, .16)), .5)
t = T(.40); w = sweep(.40, [(0, 8800), (.12, 3900), (.40, 500)])*env(t, (0, .5), (.1, .3), (.40, 0)); save('nv_off', mix(.5, (hit(.03, 1100, 6000, .004), .02, .9), (ring(.12, [(1600, .014, .5), (2700, .010, .3)]), .022, .5), (w, 0, .16)), .5)
# the ring finder: a little loudspeaker in a plastic box
save('det', mix(.09, (ring(.08, [(1480, .010, .9), (2960, .005, .3), (640, .008, .4)], 0), 0, 1), (hit(.006, 900, 4200, .0015), 0, .5)), .6)
# a light stick: the glass inside goes, then the shake
save('stick', mix(.95, (hit(.012, 2200, 9000, .0022), 0, 1), (ring(.10, [(3400, .010, .5), (5200, .007, .4), (1250, .014, .5)]), 0, .6), (hit(.010, 2600, 9500, .002), .034, .5), *[(bp(nz(.05), 900, 5200)*np.hanning(int(.05*SR)), .30+i*.085, .16+.05*(i % 2)) for i in range(5)], *[(ring(.03, [(U(4200, 7800), .004, 1)]), U(.29, .72), .10) for _ in range(16)]), .62)
for i in range(3): save(f'twig_{i}', mix(.55, (hit(.010, 1500, 9000, .0020), 0, 1), (ring(.16, [(U(820, 1100), .018, .8), (U(1700, 2300), .012, .7), (U(3000, 3900), .007, .4)], .08), 0, .9), (thump(.10, 210, 110, .016), 0, .4), *[(hit(.008, 1800, 9000, .0016), .012+abs(U(0, 1))**1.7*.24, U(.10, .5)) for _ in range(9+3*i)], (bp(nz(.4), 1400, 6500)*np.exp(-T(.4)/.09), .02, .07)), .85)
for i in range(2):
    d = .62; y = np.zeros(int(d*SR)); 
    for _ in range(46): n = int(U(.006, .05)*SR); k = int(U(0, d-.06)**1.0*SR); g = bp(rs.normal(0, 1, n), U(500, 1600), U(3200, 9500))*np.hanning(n)*U(.1, 1)**1.6; y[k:k+n] += g[:len(y)-k]
    y *= env(T(d), (0, .3), (.08, 1), (.30, .45), (.42, .9), (d, 0)); save(f'page_{i}', mix(.66, (y, 0, 1), (hit(.02, 300, 1600, .006), .05, .35)), .55)
# somebody asleep: in through the nose, where something flaps, and out again
for i in range(3):
    f0 = [31, 27, 36][i]; a = T(1.25); fl = np.clip(np.sin(2*np.pi*np.cumsum(f0*(1+.10*np.sin(2*np.pi*1.7*a)+.05*np.interp(a, [0, .6, 1.25], [0, 1, .4])))/SR), 0, 1)**2.2; x = (bp(nz(1.25), 170, 900)*fl*1.0+bp(nz(1.25), 900, 2600)*fl*.35+bp(nz(1.25), 700, 3000)*.10)*env(a, (0, 0), (.18, .5), (.75, 1), (1.1, .8), (1.25, 0)); b = T(1.05); y = (bp(nz(1.05), 260, 1500)+.4*bp(nz(1.05), 1500, 4200))*env(b, (0, 0), (.10, .55), (.5, .3), (1.05, 0))*.42; save(f'snore_{i}', room(mix(2.55, (x, 0, 1), (y, 1.42, 1)), .16, .14, 2600), .62)
# a deer that has had enough: one hard breath out
t = T(.42); x = (bp(nz(.42), 700, 2600)+.7*bp(nz(.42), 2600, 7200))*env(t, (0, 0), (.012, 1), (.10, .75), (.20, .25), (.42, 0))+.25*bp(nz(.42), 1900, 2300, 3)*env(t, (0, 0), (.02, 1), (.18, 0), (.42, 0))*2; save('snort', echo_(x) if 'echo_' in globals() else room(x, .4, .3, 3600), .8)
# on your belly: cloth, webbing and buttons over the ground, one pull at a time; and getting down there
for i in range(3):
    d = .50; t = T(d); g = np.zeros(int(d*SR));
    for _ in range(26): n = int(U(.008, .05)*SR); k = int(U(.02, d-.06)*SR); q = bp(rs.normal(0, 1, n), U(220, 700), U(1800, 5200))*np.hanning(n)*U(.15, 1)**1.5; g[k:k+n] += q[:len(g)-k]
    save(f'crawl_{i}', mix(.56, (bp(nz(d), 180, 1500)*env(t, (0, 0), (.10, .8), (.24, .55), (.36, .8), (d, 0)), 0, .55), (g*env(t, (0, .3), (.12, 1), (d, .2)), 0, .9), (thump(.12, 120, 66, .028), .34, .5), *[(ring(.04, [(U(2600, 5200), .005, 1)]), U(.05, .40), .06) for _ in range(3)]), .7)
save('prone_dn', mix(.75, (thump(.22, 108, 46, .05), 0, 1.1), (bp(nz(.4), 160, 2200)*np.exp(-T(.4)/.075), .004, .75), (hit(.05, 900, 5200, .012), .012, .35), (bp(nz(.35), 700, 5200)*np.exp(-T(.35)/.09), .13, .22), *[(ring(.06, [(U(1700, 4400), .010, 1)]), .02+U(0, .22), .09) for _ in range(7)], (thump(.12, 90, 50, .03), .15, .5)), .85)
