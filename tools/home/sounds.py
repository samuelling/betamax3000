"""The small sounds of a house: film and glass and tin, bread and butter, a kettle coming to the boil, a spade, a stone on a stone. All of it worked out here from how the things are
made: what rings and for how long, what rubs, what crackles. usage: python3 tools/home/sounds.py [name ...]   -> sounds/*.mp3 (then node tools/sounds.mjs)"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(23); ONLY = set(sys.argv[1:]); T = lambda d: np.arange(int(d*SR))/SR; U = rs.uniform
F_ = lambda x, f, k, n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x); lp = lambda x, f, n=2: F_(x, f, 'low', n); hp = lambda x, f, n=2: F_(x, f, 'high', n); bp = lambda x, a, b, n=2: F_(x, [a, b], 'band', n); nz = lambda d: rs.normal(0, 1, int(d*SR)); N = lambda x: x/(np.abs(x).max()+1e-9)
def save(n, x, peak=.8, q=5):
    if ONLY and n not in ONLY and n.rsplit('_', 1)[0] not in ONLY: return
    x = N(np.asarray(x, float))*peak
    if not n.endswith('_loop'): f = int(.006*SR); x[-f:] *= np.linspace(1, 0, f); x[:40] *= np.linspace(0, 1, 40)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); print(n, round(len(x)/SR, 2))
def mix(d, *L):
    y = np.zeros(int(d*SR))
    for x, t, g in L: i = int(t*SR); n = min(len(x), len(y)-i); y[i:i+n] += x[:n]*g
    return y
def ring(d, ms, dt=.02): t = T(d); return sum(a*np.exp(-t/dc)*np.sin(2*np.pi*f*U(1-dt, 1+dt)*t+U(0, 6)) for f, dc, a in ms)
thump = lambda d, f0, f1, dc: (lambda t: np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/(dc*.4)))/SR)*np.exp(-t/dc))(T(d)); hit = lambda d, a, b, dc: bp(nz(d), a, b)*np.exp(-T(d)/dc)
def bump(d, *P):      # an envelope: (when, how wide, how much)
    t = T(d); return sum(g*np.exp(-((t-c)/w)**2) for c, w, g in P)
def loop(x, f=.35):      # the end runs into the beginning
    k = int(f*SR); a = np.sqrt(np.linspace(0, 1, k)); y = x[:-k].copy(); y[:k] = y[:k]*a+x[-k:]*a[::-1]; return y
def room(x, wet=.10, d=.22, br=4800): n = int(d*SR); q = lp(rs.normal(0, 1, n), br)*np.exp(-np.arange(n)/SR/(d*.2)); q[:int(.005*SR)] = 0; ir = np.zeros(n); ir[0] = 1; return fftconvolve(x, ir+q/np.sqrt((q*q).sum())*wet)
def crackle(d, rate, env, lo=2000, hi=9000, dc=(.0003, .0022), heavy=2.2):      # many small sharp things, few of them loud
    y = np.zeros(int(d*SR)); t = 0
    while True:
        t += rs.exponential(1/rate)
        if t >= d-.02: break
        e = env[int(t*SR)]
        if U() > min(1, e*1.3+.02): continue
        k = U(*dc); n = int(min(.018, k*7)*SR); g = rs.pareto(heavy)+.15; f = U(lo, hi); s = np.arange(n)/SR; i = int(t*SR); n = min(n, len(y)-i); y[i:i+n] += (np.sin(2*np.pi*f*s+U(0, 6))*.5+rs.normal(0, .6, len(s)))[:n]*np.exp(-s/k)[:n]*min(g, 5)*e
    return y
def bubbles(d, rate, f0, f1, dc=(.004, .02), rise=.12, env=None):
    y = np.zeros(int(d*SR)); t = 0
    while True:
        t += rs.exponential(1/rate)
        if t >= d-.06: break
        f = np.exp(U(np.log(f0), np.log(f1))); k = U(*dc)*(900/f)**.35; s = T(min(.06, k*6)); i = int(t*SR); e = 1 if env is None else env[i]; y[i:i+len(s)] += np.sin(2*np.pi*(f*s*(1+rise*s/k*.5)))*np.exp(-s/k)*(1-np.exp(-s/.0006))*(rs.pareto(2.6)+.2)*(500/f)**.3*e
    return y
# ---- the bag of bread, the bread
for i, (d, P) in enumerate([(.42, [(.08, .05, 1), (.26, .07, .6)]), (.75, [(.12, .08, .8), (.35, .10, 1), (.60, .06, .5)]), (.55, [(.10, .07, 1), (.32, .10, .7)])]): e = bump(d, *P); save(f'bag_{i}', room(hp(crackle(d, 1500, e), 1300)+bp(nz(d), 2500, 8000)*e*.10, .06), .55)
save('tick_s', room(mix(.12, (hit(.03, 1800, 7000, .003), 0, 1), (ring(.08, [(2600, .010, .5), (4300, .007, .3)]), 0, .5), (thump(.08, 260, 150, .012), 0, .5))), .5)
save('bread_down', lp(mix(.22, (thump(.2, 170, 85, .030), 0, 1), (hit(.10, 200, 1500, .022), 0, .8), (hit(.05, 1200, 3500, .008), .004, .18)), 2600), .5); save('bread_up', bp(nz(.20), 500, 3000)*bump(.20, (.07, .04, 1), (.13, .03, .5)), .30); save('bread_shut', lp(mix(.30, (thump(.2, 140, 75, .035), 0, 1), (hit(.14, 180, 1300, .035), 0, .9), (bubbles(.18, 60, 250, 700), .03, .15)), 2200), .5)
# ---- glass and lids
def rub(d, a, b, r0, r1, P, gl=()):      # something that turns, sticks and slips
    e = bump(d, *P); t = T(d); ph = np.cumsum(np.interp(t, [0, d], [r0, r1])*(1+.35*lp(nz(d), 30)*6))/SR; pu = np.exp(-(ph % 1)*9); y = bp(nz(d), a, b)*pu*e
    if gl: imp = np.zeros(len(t)); imp[np.where(np.diff(np.floor(ph)) > 0)[0]] = 1; y = N(y)+.35*N(fftconvolve(imp*e*rs.uniform(.4, 1, len(t)), ring(.05, gl))[:len(t)])
    return y
GL = [(2310, .018, .5), (3870, .012, .45), (5640, .009, .35), (7400, .006, .2)]; save('lid_twist', room(rub(.32, 900, 5200, 60, 95, [(.14, .10, 1)], GL), .05), .45)
save('lid_off', room(mix(.35, (rub(.10, 1200, 6000, 90, 130, [(.05, .04, 1)], GL), 0, .5), (ring(.28, [(2310, .055, .7), (3880, .040, .5), (5650, .028, .35), (8100, .015, .2)]), .07, .8), (hit(.02, 2000, 8000, .002), .07, .6)), .07), .5)
save('lid_down', room(mix(.40, *[q for k, (t, g) in enumerate([(0, 1), (.075, .42), (.125, .2)]) for q in ((thump(.12, 240, 130, .016), t, g), (ring(.16, [(1870, .035, .5), (3120, .026, .45), (4730, .018, .3), (6900, .010, .2)]), t, .55*g), (hit(.03, 700, 4000, .004), t, .8*g))]), .07), .55)
KN = [(2750, .060, .5), (4420, .045, .5), (6980, .030, .4), (9300, .018, .2)]; save('knife_up', room(mix(.35, (ring(.3, KN), 0, .7), (hit(.03, 1500, 7000, .003), 0, .7), (thump(.06, 200, 120, .012), 0, .4)), .07), .42); save('knife_down', room(mix(.40, *[q for t, g in [(0, 1), (.06, .5)] for q in ((ring(.25, KN), t, .5*g), (thump(.10, 230, 140, .016), t, .8*g), (hit(.03, 900, 5000, .004), t, .8*g))]), .07), .48); save('knife_board', room(mix(.25, (thump(.12, 320, 190, .016), 0, 1), (hit(.03, 1200, 5000, .004), 0, .8), (ring(.12, KN), 0, .25)), .07), .5)
for k, (lo, hi) in {'pb': (140, 900), 'jelly': (220, 1700)}.items(): d = .62; e = bump(d, (.10, .06, 1), (.30, .10, .8), (.50, .05, .7)); save(f'dip_{k}', room(mix(d, (lp(bp(nz(d), lo, hi)*(.5+.5*np.clip(lp(nz(d), 25)*9, -1, 1)), 2600)*e, 0, 1), (bubbles(d, 90, 240, 900 if k == 'pb' else 1500, env=e), 0, .7), (ring(.12, GL), .05, .16), (ring(.12, GL), .47, .22)), .04), .5)
for i in range(3): d = U(.22, .30); e = bump(d, (d*.4, d*.24, 1)); save(f'spread_{i}', lp(bp(nz(d), 420, 3000)*(.55+.45*np.clip(lp(nz(d), 45)*7, -1, 1))*e+.25*crackle(d, 260, e, 900, 3600, (.0008, .003)), 4200), .34)
for i in range(2): d = .27; e = bump(d, (.10, .07, 1), (.19, .05, .6)); save(f'cut_{i}', room(bp(nz(d), 500, 3800)*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(np.full(int(d*SR), 58+i*9))/SR)))*e*.6+.7*crackle(d, 700, e, 900, 5200, (.0005, .0026)), .05), .42)
for i in range(3): d = .34; e = bump(d, (.06, .030, 1), (.13, .05, .55)); save(f'bite_{i}', lp(crackle(d, 900, e, 500, 3400, (.0008, .004))*.8+N(bp(nz(d), 160, 1300)*e)*2.0+thump(d, 150, 90, .03)*.8, 3600), .50)
for i in range(2): d = .95; e = bump(d, (.14, .06, 1), (.42, .07, .8), (.72, .06, .6)); save(f'chew_{i}', lp(N(bp(nz(d), 140, 900)*e)+.4*N(crackle(d, 300, e, 400, 2200, (.001, .005)))+.35*N(bubbles(d, 45, 260, 900, env=e)), 1900), .32)
# ---- a kettle
save('knob', room(mix(.22, (hit(.03, 900, 4200, .004), 0, 1), (thump(.10, 300, 180, .012), 0, .8), (rub(.12, 700, 3000, 40, 50, [(.06, .04, 1)]), .02, .25), (hit(.03, 1100, 5200, .003), .13, .9), (thump(.06, 260, 160, .010), .13, .6)), .08), .5)
d = 5.35; t = T(d); save('kettle_loop', loop(N(bp(nz(d), 180, 1500, 1)*(1+.5*np.clip(lp(nz(d), 6)*22, -1, 1)))*.75+N(bubbles(d, 160, 180, 760, (.006, .03)))*.55+N(bp(nz(d), 2200, 6000))*.10), .7)
d = 4.35; t = T(d); w = 1+.0045*np.sin(2*np.pi*5.1*t)+.004*lp(nz(d), 4)*30; ph = 2*np.pi*np.cumsum(2210*w)/SR; am = .82+.18*np.sin(2*np.pi*5.1*t+1)*.5+.10*np.clip(lp(nz(d), 18)*12, -1, 1); save('whistle_loop', loop(am*(np.sin(ph)+.22*np.sin(2*ph)+.10*np.sin(3.01*ph)+.45*np.sin(ph*1.262))+N(bp(nz(d), 1800, 6500))*.30, .5), .6)
save('kettle_up', room(mix(.40, (ring(.30, [(640, .060, .5), (1180, .050, .5), (1960, .032, .35), (3300, .018, .2)]), 0, .7), (rub(.12, 600, 3500, 70, 90, [(.05, .04, 1)]), 0, .4), (bubbles(.35, 40, 300, 900), .06, .5)), .08), .5); save('kettle_down', room(mix(.55, (ring(.36, [(610, .080, .6), (1150, .060, .5), (1900, .038, .4), (3250, .020, .2)]), 0, .9), (thump(.15, 200, 110, .025), 0, .9), (hit(.03, 700, 4000, .005), 0, .8), (ring(.2, [(1150, .04, .5), (2600, .02, .4)]), .07, .35), (bubbles(.4, 50, 260, 800), .08, .5)), .08), .6)
d = 3.35; save('pour_loop', loop(N(bubbles(d, 420, 380, 2600, (.003, .014)))*.8+N(bp(nz(d), 500, 3200)*(1+.45*np.clip(lp(nz(d), 14)*12, -1, 1)))*.42+N(hp(nz(d), 4500))*.05), .55); d = 5.35; save('drip_loop', loop(N(bubbles(d, 26, 620, 2100, (.006, .018), .2)), .3), .5)
d = .46; e = bump(d, (.10, .05, .8), (.24, .08, 1)); save('scoop', room(hp(crackle(d, 2600, e, 1800, 7000, (.0002, .0012), 3), 900)+N(bp(nz(d), 1200, 5200)*e)*.5+ring(d, [(3400, .03, .10), (5200, .02, .08)]), .05), .42); d = .42; e = bump(d, (.09, .05, 1), (.20, .07, .6)); save('grounds', lp(hp(crackle(d, 2400, e, 1200, 6000, (.0002, .0012), 3), 500)+N(bp(nz(d), 700, 3600)*e)*.6, 6000), .40)
CU = [(1780, .045, .5), (2920, .032, .5), (4650, .020, .35), (6900, .012, .2)]; save('cup_up', room(mix(.25, (ring(.2, CU), 0, .5), (hit(.02, 1200, 5000, .003), 0, .5), (thump(.05, 210, 130, .01), 0, .3)), .07), .32); save('cup_down', room(mix(.35, (ring(.28, CU), 0, .7), (thump(.12, 230, 130, .018), 0, 1), (hit(.02, 900, 4200, .004), 0, .8), (ring(.12, CU), .045, .22)), .08), .5)
d = 1.15; t = T(d); e = np.clip((t-.02)/.18, 0, 1)*np.exp(-np.clip(t-.42, 0, None)/.05); fl = .55+.45*np.sin(2*np.pi*np.cumsum(24+9*lp(nz(d), 5)*30)/SR); y = bp(nz(d), 900, 3600)*e*fl+.5*bp(nz(d), 2600, 7000)*e*fl; g = np.zeros(len(t)); s = T(.10); q = np.sin(2*np.pi*np.cumsum(np.interp(s, [0, .05, .10], [300, 170, 210]))/SR)*np.sin(np.pi*s/.10)**2; g[int(.72*SR):int(.72*SR)+len(s)] = q; save('sip', N(y)*.8+N(g)*.75, .42)
# ---- the garden: a trowel, roots let go, a pot, a can
for i in range(3): d = .52; e = bump(d, (.08, .03, 1), (.24, .10, .65)); save(f'dig_{i}', mix(d, (thump(.2, 150, 70, .035), .05, .9), (lp(crackle(d, 1700, e, 500, 4200, (.0004, .003), 2.4), 5200), 0, .9), (N(bp(nz(d), 220, 1700)*e), 0, .8), (ring(.16, [(2100, .030, .3), (3500, .020, .2)]), .06, .16)), .6)
for i in range(2): d = .50; e = bump(d, (.08, .04, 1), (.28, .05, .8)); save(f'pat_{i}', lp(mix(d, (thump(.16, 130, 68, .035), .05, 1), (thump(.16, 125, 66, .035), .25, .8), (N(bp(nz(d), 160, 1100)*e), 0, .8), (crackle(d, 500, e, 400, 2600, (.0006, .003)), 0, .35)), 2800), .55)
d = .45; save('pot', room(mix(d, (ring(.22, [(980, .022, .5), (1710, .016, .4), (2700, .010, .3)]), 0, .8), (thump(.12, 190, 110, .02), 0, .9), (hit(.04, 500, 3000, .008), 0, .6), (crackle(.3, 500, bump(.3, (.08, .06, 1)), 600, 3600), .03, .4)), .05), .5)
d = 4.35; save('shower_loop', loop(N(crackle(d, 5200, np.ones(int(d*SR)), 1400, 8200, (.0002, .0013), 3))*.55+N(bp(nz(d), 900, 6500))*.38+N(bubbles(d, 60, 300, 1200))*.25), .5); d = .7; save('can_up', room(mix(d, (ring(.4, [(420, .07, .5), (760, .06, .5), (1330, .04, .4), (2200, .025, .25)]), 0, .7), (bubbles(d, 50, 220, 700), .05, .7), (hit(.03, 800, 3500, .005), 0, .5)), .06), .5); save('leaf', bp(nz(.35), 1500, 7000)*bump(.35, (.10, .06, 1), (.22, .05, .6))*(.4+.6*np.abs(lp(nz(.35), 60)*9).clip(0, 1)), .30)
# ---- stone on stone, and the fence: a digger, a post, a hammer
for i in range(4): k = U(.8, 1.25); d = .55; save(f'stone_{i}', room(mix(d, (thump(.22, 190*k, 92*k, .034), 0, 1), (ring(.12, [(760*k, .016, .6), (1430*k, .011, .55), (2510*k, .007, .4), (4100*k, .004, .3)]), 0, .8), (hit(.05, 600, 5200, .007), 0, .9), (crackle(.35, 330, np.exp(-T(.35)/.10), 900, 5200, (.0004, .003)), .015, .35), (ring(.06, [(1500*k, .008, .5)]), U(.05, .08), .3)), .05), .75)
for i in range(2): d = .42; e = bump(d, (.16, .11, 1)); save(f'stone_rub_{i}', lp(N(bp(nz(d), 380, 3200)*e*(.4+.6*np.abs(lp(nz(d), 70)*9).clip(0, 1)))+.7*N(crackle(d, 900, e, 700, 4600, (.0005, .003))), 5200), .5)
save('stone_set', room(mix(.5, (thump(.3, 120, 62, .055), 0, 1), (hit(.10, 200, 1500, .020), 0, .8), (ring(.08, [(620, .013, .5), (1180, .009, .4)]), 0, .6)), .05), .75)
for i in range(3): k = U(.96, 1.05); d = .34; save(f'hammer_{i}', room(mix(d, (thump(.16, 330*k, 175*k, .026), 0, 1), (ring(.20, [(2140*k, .034, .5), (3380*k, .028, .5), (5210*k, .016, .4), (7900*k, .009, .25)]), 0, .75), (hit(.02, 1500, 9000, .0022), 0, 1.1)), .10, .30), .85)
for i in range(2): d = .8; e = bump(d, (.10, .035, 1), (.42, .13, .7)); save(f'digger_{i}', mix(d, (thump(.28, 120, 55, .055), .07, 1.1), (N(bp(nz(d), 180, 1500)*e), 0, .8), (lp(crackle(d, 1500, e, 400, 3600, (.0005, .004), 2.4), 4600), 0, .8), (ring(.25, [(930, .045, .4), (1660, .030, .3)]), .07, .3)), .75)
save('post_in', mix(.8, (thump(.45, 96, 46, .10), 0, 1.2), (hit(.14, 120, 900, .035), 0, .9), (ring(.14, [(310, .030, .6), (560, .020, .4)]), 0, .6), (crackle(.6, 700, np.exp(-T(.6)/.16), 500, 3200, (.0005, .003)), .03, .4)), .8); save('rail_down', room(mix(.6, (thump(.2, 240, 130, .035), 0, 1), (ring(.2, [(420, .035, .6), (890, .025, .5), (1480, .015, .35)]), 0, .8), (hit(.04, 700, 4500, .006), 0, .7), (thump(.16, 260, 150, .028), .10, .55), (ring(.16, [(450, .03, .5), (930, .02, .4)]), .10, .45)), .08), .75)
# the digger comes out of the ground; it meets a stone; what it held falls on the heap; a bar on loose dirt; a spike that gives, and is drawn
d = .55; e = bump(d, (.10, .05, 1), (.30, .10, .6)); save('digger_out', lp(mix(d, (N(bp(nz(d), 260, 2600)*e), 0, .8), (crackle(d, 900, e, 600, 4200, (.0004, .003)), 0, .7), (ring(.25, [(930, .035, .3), (1660, .025, .25)]), .06, .22)), 5200), .5)
save('rock_hit', room(mix(.7, (ring(.45, [(1240, .10, .6), (2060, .075, .5), (3170, .050, .45), (4890, .028, .3)]), 0, .9), (thump(.2, 210, 95, .035), 0, 1.1), (hit(.03, 1400, 9000, .003), 0, 1), (crackle(.4, 500, np.exp(-T(.4)/.09), 900, 5200, (.0004, .003)), .02, .45)), .10, .35), .8)
save('rock_drop', mix(.7, (thump(.3, 130, 60, .06), .02, 1.2), (hit(.10, 160, 1300, .025), .02, .9), (ring(.08, [(640, .013, .5), (1190, .009, .4)]), .02, .5), (crackle(.6, 900, bump(.6, (.05, .04, 1), (.20, .12, .5)), 500, 3800, (.0005, .003)), 0, .5), (thump(.2, 120, 66, .035), .21, .5)), .7)
d = .75; e = bump(d, (.09, .05, 1), (.26, .14, .75)); save('soil', lp(mix(d, (N(bp(nz(d), 140, 1500)*e), 0, .9), (crackle(d, 2200, e, 500, 4200, (.0004, .003), 2.4), 0, .8), (thump(.2, 110, 62, .04), .06, .8)), 4800), .6)
for i in range(3): k = U(.92, 1.08); d = .5; save(f'tamp_{i}', mix(d, (thump(.34, 104*k, 47*k, .070), 0, 1.4), (hit(.10, 130, 1000, .024), 0, .9), (crackle(.4, 800, np.exp(-T(.4)/.07), 500, 3400, (.0005, .003)), .005, .4), (ring(.30, [(780*k, .055, .4), (1490*k, .040, .3), (2630*k, .022, .2)]), .004, .16)), .8)
save('spike_bent', room(mix(.45, (thump(.12, 300, 170, .02), 0, .9), (ring(.30, [(1310, .050, .6), (1420, .046, .5), (2650, .026, .4), (4030, .015, .3)]), 0, .9), (hit(.02, 1500, 8000, .002), 0, 1), (rub(.12, 1200, 5200, 120, 60, [(.05, .04, 1)], [(3100, .02, .4)]), .02, .4)), .10, .30), .8)
save('spike_out', room(mix(.5, (rub(.22, 700, 4200, 150, 230, [(.10, .07, 1)], [(2300, .012, .4)]), 0, .7), (ring(.14, [(3900, .030, .5), (6100, .02, .4)]), .20, .35), (ring(.12, [(4100, .025, .5), (6600, .018, .4)]), .36, .22)), .08), .4)
# ---- an evening in the hill country
def cicada(d, fc, rate, swell, ph, bw=520):
    t = T(d); r = rate*(1+.05*np.sin(2*np.pi*.9*t+ph)); p = np.cumsum(r)/SR; tr = (np.exp(-((p % 1)*5.5))+.55*np.exp(-(((p*2) % 1)*7)))*(.6+.4*np.sin(2*np.pi*p/11)**2); c = bp(nz(d), fc-bw, fc+bw, 2); c = N(c)*.6+np.sin(2*np.pi*np.cumsum(fc*(1+.004*lp(nz(d), 30)*20))/SR)*.4; return c*tr*swell(t)
d = 13.0; sw = lambda f, p, k=2: (lambda t: (.5+.5*np.sin(2*np.pi*f*t+p))**k); y = cicada(d, 5200, 148, sw(1/6, 0), 0)+.8*cicada(d, 6300, 176, sw(1/4, 2), 1)+.7*cicada(d, 4550, 122, sw(1/12, 4, 1), 2)+.45*cicada(d, 7300, 205, sw(1/3, 1, 3), 3)
def cricket(d, f, every, n=3):
    y = np.zeros(int(d*SR)); t = U(0, every)
    while t < d-.2:
        for j in range(n): s = T(.020); i = int((t+j*.036)*SR); y[i:i+len(s)] += np.sin(2*np.pi*f*U(.995, 1.005)*s)*np.sin(np.pi*s/.020)**1.5
        t += every*U(.94, 1.06)
    return y
save('cicada_loop', loop(N(y)*.62+N(cricket(d, 4150, .52)+.6*cricket(d, 4420, .61, 4)+.4*cricket(d, 3890, .47))*.30+N(bp(nz(d), 2500, 9000, 1))*.035, .9), .5)
d = 6.7; t = T(d); rev = (t % (6.0/2))/3.0; creak = sum((lambda x, i: np.pad(x, (i, 0))[:len(t)])(np.pad(rub(.55, 700, 2600, 34, 62, [(.2, .12, 1), (.38, .06, .6)], [(1240, .028, .6), (1870, .020, .5), (2930, .012, .3)])*g, (0, len(t))), int(s*SR)) for s, g in [(.35, 1), (3.35, .8)]); clk = mix(d, *[q for s, g in [(1.55, 1), (4.55, .9), (2.9, .4), (5.9, .4)] for q in ((thump(.2, 150, 82, .03), s, g), (ring(.4, [(510, .08, .5), (870, .06, .4), (1530, .035, .3)]), s, .5*g))])
save('windmill_loop', loop(N(lp(nz(d), 420, 1)*(1+.35*np.sin(2*np.pi*t/3)))*.16+N(creak)*.62+N(clk)*.60+N(bp(nz(d), 700, 2600)*(.5+.5*np.sin(2*np.pi*2.0*t+1))**2)*.030, .7), .6)
def voice(F, A, br=.02):      # a throat a long way off: its pitch, how loud, and air
    n = len(F); ph = 2*np.pi*np.cumsum(F)/SR; y = sum(np.sin(k*ph+k)*a for k, a in [(1, 1), (2, .55), (3, .28), (4, .12), (5, .06)]); return (y+rs.normal(0, 1, n)*br*6)*A
far = lambda x, d=2.4, wet=.9, br=1900: room(lp(x, br, 1), wet, d, br)
def howl(d, P, f=1.0): t = T(d); F = np.interp(t, [p[0]*d for p in P], [p[1]*f for p in P])*(1+.012*np.sin(2*np.pi*5.6*t)*np.clip(t/d*2-.3, 0, 1)+.006*lp(nz(d), 9)*18); return voice(F, np.sin(np.pi*np.clip(t/d, 0, 1))**.55*np.clip(t/.06, 0, 1))
yip = lambda f: (lambda t: voice(np.interp(t, [0, .05, .12], [f*.75, f*1.35, f*.8]), np.sin(np.pi*t/.12)**.8))(T(.12))
d = 6.2; save('coyote_0', far(mix(d, (howl(1.9, [(0, 470), (.18, 860), (.55, 905), (1, 640)]), .1, 1), (howl(1.5, [(0, 560), (.2, 1080), (.6, 1010), (1, 700)]), 1.5, .7), *[(yip(U(820, 1300)), 2.5+i*U(.15, .22), U(.35, .8)) for i in range(9)])), .5, 6)
d = 5.6; save('coyote_1', far(mix(d, *[(yip(U(780, 1350)), .1+i*U(.13, .21), U(.3, .9)) for i in range(7)], (howl(2.1, [(0, 430), (.12, 790), (.45, 830), (.8, 760), (1, 520)]), 1.3, 1), *[(yip(U(900, 1500)), 2.6+i*U(.12, .2), U(.3, .7)) for i in range(6)])), .5, 6)
def horn(d): t = T(d); a = np.clip(t/.10, 0, 1)*np.clip((d-t)/.14, 0, 1); return sum(sum(np.sin(2*np.pi*f*h*U(.998, 1.002)*t+U(0, 6))/h**1.15 for h in range(1, 8)) for f in (311, 370, 415, 494, 622))*a*(1+.03*lp(nz(d), 12)*20)
d = 13.5; w = mix(d, (horn(2.7), .1, 1), (horn(2.6), 3.5, 1), (horn(.8), 6.9, .95), (horn(3.0), 8.3, 1)); t = T(d); save('train', mix(d+2.6, (N(far(w, 3.2, 1.2, 1300)), 0, 1), (N(lp(nz(d), 160))*np.clip(t/3, 0, 1)*np.clip((d-t)/3, 0, 1), 0, .16)), .5, 6)
