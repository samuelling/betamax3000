"""Every sound the later battle added, made here: the game's own recordings cut, stretched and layered, and struck, blown or motor sounds worked out
from their modes. usage: python3 tools/foley.py [name ...]   -> sounds/*.mp3"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(11); ONLY = set(sys.argv[1:]); T = lambda d: np.arange(int(d*SR))/SR
def rec(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'sounds/{n}.mp3', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
def save(n, x, peak=.9, q=5, ch=1):
    if ONLY and n.rsplit('_', 1)[0] not in ONLY and n not in ONLY: return
    x = np.asarray(x); x = x/np.abs(x).max()*peak; f = int(.004*SR); 
    if ch == 1: x = x.copy(); x[-f:] *= np.linspace(1, 0, f)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); m = x if x.ndim == 1 else x.mean(1); S = np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; F = np.fft.rfftfreq(len(m), 1/SR); print(f'{n:16s} {len(m)/SR:6.2f} s  rms {np.sqrt((m*m).mean()):.3f}  centre {(S*F).sum()/S.sum():6.0f} Hz')
F_ = lambda x, f, k, n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x); lp = lambda x, f, n=2: F_(x, f, 'low', n); hp = lambda x, f, n=2: F_(x, f, 'high', n); bp = lambda x, a, b, n=2: F_(x, [a, b], 'band', n)
rate = lambda x, r: np.interp(np.arange(0, len(x)-1, r), np.arange(len(x)), x); sat = lambda x, d=2.: np.tanh(x/np.abs(x).max()*d)/np.tanh(d); nz = lambda d: rs.normal(0, 1, int(d*SR)); U = rs.uniform
def ring(d, ms, dt=.03): t = T(d); return sum(a*np.exp(-t/dc)*np.sin(2*np.pi*f*U(1-dt, 1+dt)*t+U(0, 6)) for f, dc, a in ms)
def mix(d, *L):
    y = np.zeros(int(d*SR))
    for x, t, g in L: i = int(t*SR); n = min(len(x), len(y)-i); y[i:i+n] += x[:n]*g
    return y
thump = lambda d, f0, f1, dc: (lambda t: np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/(dc*.45)))/SR)*np.exp(-t/dc))(T(d)); hit = lambda d, a, b, dc: bp(nz(d), a, b)*np.exp(-T(d)/dc); N = lambda x: x/np.abs(x).max()
def room(x, d=.28, wet=.25, br=5200):
    n = int(d*SR); ir = np.zeros(n); ir[0] = 1; q = lp(rs.normal(0, 1, n), br)*np.exp(-np.arange(n)/SR/(d*.22)); q[:int(.004*SR)] = 0; return fftconvolve(x, ir+q/np.sqrt((q*q).sum())*wet)
# ---- the fifty
P, G, C, B = rec('shot_player'), rec('shot_mg'), rec('autocannon_0'), rec('bolt')
for i in range(3):
    k = U(.97, 1.03); y = mix(.98, (N(rate(P, .64*k)), 0, .85), (N(rate(G, .74*k)), 0, .75), (lp(N(rate(C, 1.22*k)), 1500), 0, .55), (thump(.5, 104, 37, .085), .001, 1.25), (hp(nz(.004), 2500), 0, .25), (hp(N(rate(B, .82*k)), 900), .036, .26), (hit(.03, 1200, 5200, .006), .058, .18)); y = lp(sat(y, 2.7), 9800); y *= np.clip((.98-T(.98))/.30, 0, 1)**1.4; save(f'shot_50_{i}', y, .95)
save('gun_rack', mix(.72, (N(rate(B, .70)), 0, .8), (thump(.2, 170, 80, .03), .01, .5), (N(rate(rec('mag_in'), .62)), .25, 1), (thump(.2, 150, 70, .035), .262, .7), (ring(.3, [(1450, .05, .3), (2350, .035, .2), (3900, .02, .12)]), .262, .35)), .8)
t = T(2.3); save('hiss', bp(nz(2.3), 1900, 9000)*(np.exp(-t/.55)*(1-np.exp(-t/.02)))*(1+.25*bp(nz(2.3), 4, 14)*8)+mix(2.3, *[(ring(.05, [(U(2200, 5200), .008, 1)]), U(.1, 1.9), .10) for _ in range(12)]), .6)
save('clack', mix(.26, (hp(N(rate(rec('mag_in'), 1.42)), 700), 0, .7), (hit(.02, 1500, 7000, .003), 0, .9), (hit(.02, 1100, 5200, .004), .062, .8), (ring(.1, [(2100, .012, .5), (3400, .009, .3)]), .062, .5)), .75)
SW, SS = rec('switch'), rec('step_sand_0'); save('vault', mix(.62, (lp(N(rate(rec('throw'), .72)), 3800), 0, .55), (N(rate(SS, .8)), .14, .5), (lp(N(SW), 2600), .20, .35), (thump(.25, 120, 60, .05), .33, .75), (N(rate(rec('step_sand_1'), .9)), .33, .6)), .8)
# ---- the slide: going down on a hip, the ground going by underneath (a loop: it closes on itself), getting up
def grains(names, d, n, lo, hi, ln):
    y = np.zeros(int(d*SR)); src = [N(rec(k)) for k in names]
    for _ in range(int(n*d)): x = rate(src[rs.integers(len(src))], U(lo, hi)); m = int(U(*ln)*SR); i = rs.integers(max(1, len(x)-m)); g = x[i:i+m]; g = g*np.hanning(len(g)); j = (rs.integers(len(y))+np.arange(len(g)))%len(y); np.add.at(y, j, g*U(.4, 1))
    return N(y)
def round_(x): m = int(.12*SR); return np.concatenate([x, x[:m]])
def circ(x, a, b): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X*(1/(1+(a/np.maximum(f, 1))**4))*(1/(1+(f/b)**4)), len(x))
def slow(n, a, b, k): w = circ(rs.normal(0, 1, n), a, b); return np.clip(1+k*w/w.std(), .15, 2.4)
_n = int(1.7*SR); _w = lambda a, b: N(circ(rs.normal(0, 1, _n), a, b))
save('scrape_sand', round_(grains(['step_sand_0', 'step_sand_1', 'step_sand_2'], 1.7, 95, .62, 1.15, (.05, .13))*.9+_w(650, 4200)*slow(_n, 5, 26, .32)*.42+_w(2600, 9000)*slow(_n, 9, 40, .5)*.12+_w(70, 210)*slow(_n, 3, 12, .35)*.55), .7)
save('scrape_hard', round_(grains(['step_hard_0', 'step_hard_1', 'step_sand_1'], 1.7, 60, .7, 1.3, (.03, .08))*.35+_w(1300, 5200)*slow(_n, 7, 30, .30)*.62+_w(3000, 9500)*slow(_n, 12, 45, .5)*.20+_w(180, 520)*slow(_n, 5, 20, .3)*.34+_w(70, 190)*.30), .65)
save('slide_in', mix(.62, (lp(N(rate(rec('throw'), .60)), 3200), 0, .75), (thump(.22, 125, 58, .045), .055, 1.0), (N(rate(rec('step_sand_1'), .72)), .045, .85), (bp(nz(.40), 1800, 7500)*np.exp(-((T(.40)-.09)/.07)**2), 0, .30), *[(ring(.10, [(U(1500, 4200), U(.008, .02), 1)]), U(.05, .30), .10) for _ in range(7)]), .85)
save('slide_up', mix(.52, (lp(N(rate(rec('throw'), .86)), 3600), 0, .6), (bp(nz(.35), 1600, 7000)*np.exp(-((T(.35)-.10)/.08)**2), 0, .28), (N(rate(rec('step_sand_0'), .92)), .20, .55), *[(ring(.08, [(U(1700, 4600), U(.007, .016), 1)]), U(.04, .30), .09) for _ in range(5)]), .7)
# ---- feet and surfaces
for i in range(3):
    s = N(rec(f'step_sand_{i}')); m = ring(.34, [(112, .055, 1), (188, .045, .7), (292, .032, .5), (430, .022, .32), (690, .012, .18)], .10); save(f'step_wood_{i}', room(mix(.42, (m, 0, .8), (hit(.03, 300, 2400, .006), 0, .55), (hp(rate(s, 1.1), 1500), 0, .20), (hit(.05, 700, 3000, .010), U(.09, .13), .13)), .22, .30, 3600), .7)
    save(f'step_hard_{i}', mix(.30, (hit(.05, 700, 4600, .009), 0, .8), (thump(.12, 130, 70, .020), 0, .55), (hp(rate(s, 1.35), 1900)*np.exp(-T(len(rate(s, 1.35))/SR)[:len(rate(s, 1.35))]/.06), .004, .4), (hit(.04, 1200, 6000, .007), U(.06, .09), .28)), .6)
    save(f'impact_wood_{i}', mix(.46, (hit(.012, 1100, 8000, .003), 0, 1), (ring(.25, [(330, .040, .9), (560, .034, .7), (910, .026, .5), (1480, .016, .35), (2300, .010, .2)], .12), 0, .75), *[(hit(.012, 1500, 7500, .002), .012+abs(U(0, 1))**2*.20, U(.1, .45)) for _ in range(9)]), .8)
for i in range(2): save(f'impact_plaster_{i}', mix(.78, (hit(.10, 180, 1500, .022), 0, 1), (thump(.12, 160, 80, .022), 0, .5), (hp(nz(.004), 1500), 0, .4), (bp(nz(.6), 1400, 6500)*np.exp(-T(.6)/.16), .02, .14), *[(hit(.014, 900, 5200, .003), .05+U(0, 1)**1.6*.62, U(.05, .28)) for _ in range(20)]), .75)
for i in range(3):
    L = [(hit(.03, 2600, 13000, .006), 0, .9)]
    for _ in range(70): f = U(2100, 9500); L.append((ring(.22, [(f, U(.010, .055), 1), (f*U(1.4, 1.9), U(.006, .03), .5)], .01), U(0, 1)**2.4*.62, U(.04, .30)))
    for _ in range(16): L.append((ring(.2, [(U(3800, 8800), U(.02, .07), 1)], .01), .30+U(0, .55), U(.03, .11)))
    save(f'glass_{i}', mix(1.1, *L), .75)
R = N(rec('impact_rock')); save('debris', mix(1.5, *[(rate(R, U(.6, 1.7)), U(0, 1)**1.5*1.05, U(.08, .5)) for _ in range(26)], *[(hit(.02, 800, 6000, .004), U(0, 1)**1.3*1.3, U(.05, .22)) for _ in range(40)]), .7)
save('helmet', mix(.55, (hit(.004, 2500, 12000, .001), 0, .8), (ring(.5, [(1830, .10, .9), (2940, .13, .8), (4510, .09, .55), (6320, .05, .3)], .02), 0, .6), (thump(.10, 210, 120, .018), 0, .5)), .7)
save('kill', mix(.24, (thump(.2, 190, 62, .040), 0, 1), (hit(.02, 900, 5000, .004), 0, .55), (N(rate(rec('hit_kill'), .84)), .012, .45)), .8); save('ui_tick', mix(.10, (ring(.09, [(1320, .016, 1), (2640, .010, .4)], 0), 0, 1)), .5)
save('brass', mix(.52, *[(ring(.22, [(U(3000, 3500), .045, 1), (U(5000, 5600), .035, .7), (U(7300, 8200), .02, .4)], .01), a, g) for a, g in ((0, 1), (.105, .55), (.172, .34), (.222, .22), (.258, .14))]), .5)
# ---- hands
save('slap', mix(.26, (hit(.05, 260, 2600, .011), 0, 1), (thump(.14, 190, 90, .025), 0, .8), (lp(N(rate(rec('mag_in'), 1.1)), 4200), .003, .5)), .8); save('pin', mix(.34, (hp(N(rate(SW, 1.6)), 1800), 0, .3), (ring(.28, [(4150, .06, 1), (6200, .045, .6), (8900, .02, .3)]), .055, .5), (hit(.012, 2500, 9000, .002), .05, .7)), .55); save('lever', mix(.36, (hit(.01, 1500, 8000, .002), 0, .8), (ring(.3, [(2480, .075, .9), (3870, .05, .6), (5600, .03, .3)]), .004, .7)), .55)
save('tube_up', mix(.7, (lp(N(rate(SW, .70)), 3000), 0, .8), (thump(.2, 150, 80, .04), .30, .8), (hit(.05, 300, 1900, .012), .30, .6), (lp(N(rate(rec('throw'), .8)), 2400), .02, .3)), .7); tb = [(158, .13, 1), (331, .10, .7), (522, .07, .45), (870, .04, .25)]; save('tube_drop', mix(1.0, (ring(.6, tb), 0, .8), (N(rec('step_sand_2')), 0, .6), (ring(.5, tb), .27, .42), (N(rate(rec('step_sand_1'), 1.1)), .27, .3), (ring(.4, tb), .44, .18)), .7)
# ---- doors, tubes, fuel, alarms
for i in range(2): save(f'door_kick_{i}', room(mix(1.15, (N(lp(rec(f'explosion_small_{i}'), 700)[:int(.4*SR)])*np.exp(-T(.4)/.10)[:int(.4*SR)], 0, .55), (ring(.5, [(74, .10, 1), (118, .08, .9), (171, .06, .7), (262, .04, .5), (415, .025, .35)], .08), 0, 1.1), (hit(.02, 900, 8000, .004), 0, .9), (ring(.2, [(1240, .03, .5), (2130, .025, .4), (3350, .018, .3)]), .012, .35), *[(hit(.014, 1300, 8000, .003), .01+U(0, 1)**2*.28, U(.1, .5)) for _ in range(16)], (ring(.4, [(92, .07, 1), (150, .05, .7), (240, .03, .4)], .1), .25+i*.03, .55), (hit(.03, 400, 3000, .008), .25+i*.03, .4)), .5, .45, 3000), .95)
save('mortar', room(mix(1.4, (thump(.7, 150, 52, .10), 0, 1), (lp(nz(.5), 520)*np.exp(-T(.5)/.055), 0, .8), (bp(nz(.4), 200, 1300)*np.exp(-T(.4)/.12), .02, .18)), .9, .5, 1100), .8); RK = N(rec('rocket')); save('rpg', mix(1.7, (thump(.3, 170, 60, .05), 0, .9), (rate(RK, 1.14), .01, .9), (bp(nz(1.4), 900, 5200)*np.exp(-T(1.4)/.42), .05, .18)), .9)
E0 = N(rec('explosion_small_0')); save('propane', mix(2.0, (rate(E0, 1.12), 0, .8), (ring(1.1, [(398, .28, .8), (842, .22, .7), (1319, .16, .5), (2050, .09, .35)]), .01, .34), (bp(nz(1.6), 160, 1900)*np.sin(np.clip(T(1.6)/.9, 0, 1)*np.pi)**1.2, .05, .30), (bp(nz(.5), 2400, 9000)*np.exp(-T(.5)/.09), 0, .4)), .95)
t = T(2.5); f = np.where((t*3.2)%1 < .5, 860., 1180.); save('car_alarm', room(bp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.6+.4*np.sin(2*np.pi*np.cumsum(f*2)/SR), 500, 4600)*np.clip((2.5-t)/.05, 0, 1), .5, .35, 3800), .5)
save('static', bp(nz(.62), 500, 11000)*(.7+.3*np.sign(np.sin(2*np.pi*60*T(.62))))*np.clip((.62-T(.62))/.18, 0, 1), .5); t = T(2.0); mt = lp(sum(np.sign(np.sin(2*np.pi*np.cumsum(58*k*np.clip(t/.9, .25, 1))/SR))/k for k in (1, 2, 3, 5)), 900)*np.clip(t/.5, 0, 1)*np.clip((2-t)/.4, 0, 1); save('tape_in', mix(2.1, (N(rate(rec('mag_in'), .60)), 0, .8), (thump(.2, 110, 60, .05), .02, .7), (mt, .22, .10), (bp(nz(2.0), 300, 2400)*np.clip(t/.5, 0, 1)*np.clip((2-t)/.4, 0, 1), .22, .05), (N(rate(rec('mag_out'), .58)), .80, .6), (hit(.03, 500, 3500, .008), 1.42, .6), (thump(.15, 130, 70, .03), 1.42, .5)), .7)
def buzz(d, fs, top, am, nl, br):                                          # small motors: a stack of harmonics for each, drifting, that joins its own tail
    t = T(d); y = np.zeros(len(t))
    for f in fs:
        f = round(f*d)/d; w = 2*np.pi*f*t+.35*np.sin(2*np.pi*round(1.7*d)/d*t+U(0, 6))+.2*np.sin(2*np.pi*round(3.1*d)/d*t+U(0, 6))
        for k in range(1, int(top/f)): y += np.sin(k*w+U(0, 6))/k**.82*(1.7 if k % 2 == 0 else 1)
    n = nz(d+.4); n = bp(n, 900, 7000); c = int(.4*SR); n2 = n[:len(t)].copy(); r = np.sqrt(np.linspace(0, 1, c)); n2[:c] = n2[:c]*r+n[len(t):len(t)+c]*np.sqrt(1-np.linspace(0, 1, c)); y = y/np.abs(y).max()+n2/np.abs(n2).max()*nl; y *= 1+am*np.sin(2*np.pi*round(7*d)/d*t); return sosfiltfilt(butter(1, br, 'low', fs=SR, output='sos'), y)
save('drone_loop', buzz(4., (192, 199, 207, 214), 6500, .06, .25, 5200), .6); save('whine', buzz(3., (318, 331, 342, 357), 8000, .10, .16, 7000), .6); t = T(.95); save('drone_break', mix(.95, (hit(.03, 700, 9000, .008), 0, 1), (ring(.2, [(900, .03, .5), (1700, .02, .4)]), 0, .5), (lp(np.sign(np.sin(2*np.pi*np.cumsum(340*np.exp(-t*2.6)+30)/SR)), 3000)*np.exp(-t/.4)*.35, 0, 1), *[(hit(.012, 1500, 8000, .003), U(0, .7), U(.1, .5)) for _ in range(12)]), .8)
d = 6.; n = nz(d+1); t = T(d+1); w = lp(n, 420)*3+bp(n, 420, 1700)*.5; am = lp(rs.normal(0, 1, len(t)), 5, 1); w *= .75+.5*am/np.abs(am).max(); c = SR; q = np.linspace(0, 1, c); y = w[:int(d*SR)].copy(); y[:c] = y[:c]*np.sqrt(q)+w[int(d*SR):int(d*SR)+c]*np.sqrt(1-q); save('wind_loop', y, .7); save('heart', mix(.62, (thump(.25, 74, 40, .055), 0, 1), (thump(.25, 66, 38, .05), .235, .72)), .9)
# ---- the long guns: the blast, and then what the country round about gives back
def echo(x, d, L, lo=.0): return mix(d, (x, 0, 1), *[(lp(x, f), t, g) for t, f, g in L])
def tail(d, a, br, dc): t = T(d); return N(lp(nz(d), br, 1)*np.exp(-t/dc)*(1-np.exp(-t/a)))
S5 = rec('shot_50_0') if not ONLY else rec('shot_50_0')
for i in range(2):
    k = U(.98, 1.03); y = mix(.95, (N(rate(P, .58*k)), 0, .90), (lp(N(rate(C, .92*k)), 1200), 0, .62), (thump(.55, 128, 34, .095), .001, 1.30), (hp(nz(.005), 3200)*np.exp(-T(.005)/.0015), 0, .55), (N(rate(G, .60*k)), .002, .35)); y = sat(y, 2.2)
    save(f'shot_338_{i}', mix(2.9, (y, 0, 1), (tail(2.7, .03, 900, .62), .03, .20), (lp(y, 1400), .19, .16), (lp(y, 900), .43, .115), (lp(y, 620), .78, .080), (lp(y, 420), 1.24, .050), (lp(y, 320), 1.75, .030)), .96, 4)
    y = mix(1.1, (N(rate(S5, .80*k))[:int(1.0*SR)], 0, .8), (N(rate(P, .47*k)), 0, .85), (thump(.75, 112, 28, .13), .001, 1.45), (hp(nz(.006), 2600)*np.exp(-T(.006)/.002), 0, .5), (lp(N(rate(C, .70*k)), 900), 0, .7)); y = sat(y, 2.6)
    save(f'shot_107_{i}', mix(3.1, (y, 0, 1), (tail(2.9, .03, 760, .72), .03, .24), (lp(y, 1200), .20, .17), (lp(y, 800), .47, .12), (lp(y, 520), .86, .085), (lp(y, 360), 1.36, .055)), .97, 4)
save('shot_40', room(mix(.9, (thump(.34, 235, 74, .060), 0, 1.2), (lp(nz(.30), 900)*np.exp(-T(.30)/.045), 0, .75), (ring(.30, [(196, .06, 1), (412, .045, .6), (655, .03, .35)], .02), .002, .55), (hit(.02, 900, 5200, .003), 0, .35), (N(rate(rec('bolt'), .9)), .075, .16)), .5, .25, 2600), .9)
B0 = rec('bolt'); MI = rec('mag_in'); steel = lambda d, a=1.: ring(d, [(1180, .030*a, .9), (1910, .024*a, .8), (2870, .018*a, .6), (4240, .012*a, .45), (6350, .008*a, .25)], .02)
slide_ = lambda d, a, b: bp(nz(d), a, b)*np.sin(np.pi*np.clip(T(d)/d, 0, 1))**.8
save('bolt_up', mix(.20, (hit(.012, 1400, 9000, .0025), 0, .8), (steel(.14, .7), .001, .55), (slide_(.07, 1800, 6500), .012, .16), (hit(.010, 900, 5200, .003), .085, .55), (thump(.08, 240, 120, .015), .085, .4)), .62)
save('bolt_back', mix(.36, (slide_(.15, 1300, 7200), 0, .34), (slide_(.13, 300, 1200), .01, .30), (hit(.016, 700, 6000, .004), .150, 1), (steel(.20), .150, .7), (thump(.12, 190, 88, .026), .150, .85), *[(hit(.006, 2500, 9000, .0015), U(.02, .13), U(.05, .14)) for _ in range(6)]), .78)
save('bolt_fwd', mix(.36, (slide_(.12, 1200, 6600), 0, .36), (slide_(.11, 280, 1100), .005, .28), (N(rate(MI, 1.35))[:int(.1*SR)], .035, .22), (hit(.018, 600, 5200, .005), .125, 1), (steel(.18, .8), .126, .55), (thump(.14, 170, 80, .030), .125, 1)), .80)
save('bolt_dn', mix(.22, (hit(.012, 1000, 7000, .003), .030, 1), (slide_(.04, 1500, 6000), 0, .25), (thump(.09, 220, 105, .020), .030, .8), (steel(.14, .55), .031, .45)), .70)
def breath(d, out): t = T(d); e = np.sin(np.pi*np.clip(t/d, 0, 1)**(.55 if out else 1.25))**1.4; n = nz(d); return (bp(n, 420, 980)*(.9 if out else .35)+bp(n, 1500, 3100)*(.5 if out else .9)+bp(n, 4200, 8200)*(.12 if out else .34))*e
save('breath_in', breath(.52, False), .42); save('breath_out', mix(1.05, (breath(1.0, True), 0, 1), (lp(nz(1.0), 260)*np.sin(np.pi*np.clip(T(1.0)/1.0, 0, 1)**.5)**2, 0, .35)), .48)
save('bipod', mix(.30, (hit(.010, 1300, 7000, .003), 0, .7), (steel(.10, .5), 0, .35), (hit(.012, 900, 5200, .004), .062, .8), (thump(.12, 160, 78, .028), .115, 1), (hit(.03, 260, 2400, .008), .115, .6)), .62); save('zoom', mix(.13, *[(hit(.005, 2600, 9500, .0013), i*.026, .9-.16*i) for i in range(4)], (slide_(.10, 900, 3200), 0, .12)), .42)
save('switch_big', mix(.62, (lp(N(rate(SW, .74)), 4200), 0, .8), (thump(.18, 150, 72, .035), .20, .7), (hit(.03, 320, 2600, .008), .20, .5), (steel(.10, .5), .215, .22), (lp(N(rate(rec('throw'), .72)), 2600), .02, .35)), .72)
save('crack', mix(.42, (hp(nz(.004), 2800)*np.exp(-T(.004)/.0011), 0, 1.3), (hit(.03, 1400, 11000, .0035), .0005, 1), (lp(hit(.2, 300, 2600, .045), 3000), .012, .28)), .92); y = lp(N(rate(P, .50)), 620); save('shot_far_338', mix(2.8, (y, 0, 1), (thump(.6, 90, 34, .12), 0, .9), (tail(2.6, .08, 420, .70), .04, .55), (lp(y, 380), .36, .40), (lp(y, 300), .84, .24), (lp(y, 240), 1.42, .14)), .85)
# ---- the launcher's drum
save('drum_open', mix(.42, (hit(.014, 1200, 7000, .003), 0, .8), (steel(.14, .7), .001, .5), (slide_(.18, 700, 4200), .03, .22), (thump(.14, 150, 74, .032), .20, .9), (hit(.02, 500, 3800, .006), .20, .6)), .72)
save('drum_close', mix(.36, (slide_(.12, 700, 4200), 0, .20), (hit(.018, 600, 5600, .005), .13, 1), (steel(.20, .9), .131, .65), (thump(.16, 165, 78, .030), .13, 1)), .80); save('drum_click', mix(.14, *[(hit(.008, 1500, 8000, .0018), i*.035, .8-.2*i) for i in range(3)], (steel(.08, .4), .07, .3)), .55)
save('shell_in', mix(.24, (slide_(.08, 500, 2600), 0, .35), (thump(.12, 210, 110, .022), .075, 1), (hit(.014, 800, 4600, .004), .075, .7), (ring(.14, [(620, .03, .7), (1450, .018, .4)]), .076, .5)), .70)
