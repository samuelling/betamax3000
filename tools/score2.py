"""One tune, eight tapes. The epilogue (score.py home()) plays it forwards, in major, on an electric piano. Every battle has the same tune in its own key, mode and speed, and the game
plays those backwards, at the speed of the tape. Two layers that keep time with each other: 'a' the air (pads, the tune), 'b' the blood (bass, drums), which comes up with the shooting.
The camcorder mission (bridge) has it forwards, and turns it round for as long as something is being filmed.
usage: python3 tools/score2.py [beach sandwich ship bomb port boston school ash bridge]   -> sounds/mu_<tape>_a.mp3, _b.mp3 and sounds/mu_len.json"""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from score import SR, saw, env, Loop, filt, verb, wob, chorus, D, gate, tape
MODE = dict(minor=[0, 2, 3, 5, 7, 8, 10], dorian=[0, 2, 3, 5, 7, 9, 10], major=[0, 2, 4, 5, 7, 9, 11], mixo=[0, 2, 4, 5, 7, 9, 10], phryg=[0, 1, 3, 5, 7, 8, 10], harm=[0, 2, 3, 5, 7, 8, 11])
TUNE = [(0, 0, 4), (0, 6, 6), (0, 10, 7), (1, 0, 9), (1, 8, 8), (2, 4, 7), (2, 10, 6), (3, 0, 7), (3, 8, 4), (4, 0, 5), (4, 6, 7), (4, 10, 8), (5, 0, 9), (5, 8, 11), (6, 0, 10), (6, 8, 9), (7, 0, 8), (8, 4, 6), (8, 10, 8), (9, 0, 9), (9, 8, 7), (10, 0, 10), (10, 6, 9), (10, 10, 7), (11, 0, 8), (12, 0, 7), (12, 6, 5), (12, 10, 7), (13, 0, 5), (13, 8, 7), (14, 0, 4), (14, 8, 2)]
ROOT = [0, 0, 5, 5, 3, 3, 4, 4, 2, 5, 1, 4, 3, 3, 0, 4]
hz = lambda m: 440*2**((m-69)/12); rs = np.random.default_rng(3000)
class Key:
    def __init__(s, tonic, mode): s.t = tonic; s.m = MODE[mode]
    def __call__(s, d, o=0): return s.t+s.m[d % 7]+12*(d//7)+12*o
def voices(K, roots, lo, hi):                          # four voices that move as little as they can
    from itertools import product; out = []; pv = None
    for r in roots:
        best = None; add = (0, 2, 4, 8 if (K(r+8)-K(r)) % 12 == 2 else 6)        # a ninth, unless it would grind against the root
        for v in product(*[[m for m in range(lo, hi+1) if m % 12 == K(r+a) % 12] for a in add]):
            v = sorted(v); gap = [b-a for a, b in zip(v, v[1:])]; c = sum(9 for g in gap if g < 2)+sum(3 for g, m in zip(gap, v) if g < 4 and m < 54)+sum(max(0, g-9) for g in gap)+(sum(abs(a-b) for a, b in zip(v, pv)) if pv else abs(np.mean(v)-(lo+hi)/2)*2)
            if best is None or c < best[0]: best = (c, v)
        pv = best[1]; out.append(pv)
    return out
# ---- instruments: each takes a frequency and a length in samples
def bell(f, n, v=1): t = np.arange(n)/SR; return (np.sin(2*np.pi*f*t+1.5*v*np.exp(-t/.12)*np.sin(2*np.pi*f*3.003*t))+.28*np.sin(2*np.pi*f*2.001*t)*np.exp(-t/.25))*np.exp(-t/.55)*np.clip(t/.003, 0, 1)*np.clip((n/SR-t)/.1, 0, 1)
def pluck(f, n, v=1, br=1.):                                              # a string: every overtone dies faster than the one below
    t = np.arange(n)/SR; y = np.zeros(n)
    for k in range(1, int(min(6500, 2600*br+f*4)/f)+1): y += np.sin(2*np.pi*f*k*np.sqrt(1+.00012*k*k)*t+k*1.7)*abs(np.sin(np.pi*k*.21))/k**1.15*np.exp(-t*(1.1+.16*k*k**.35*(f/220)**.4))
    return y*np.clip(t/.0015, 0, 1)*np.clip((n/SR-t)/.15, 0, 1)*1.3
def sonar(f, n, v=1): t = np.arange(n)/SR; return (np.sin(2*np.pi*f*t*(1+.0012*np.exp(-t/.05)))+.10*np.sin(4*np.pi*f*t)*np.exp(-t/.2))*np.exp(-t/1.1)*np.clip(t/.008, 0, 1)*np.clip((n/SR-t)/.3, 0, 1)
def horn(f, n, v=1): t = np.arange(n)/SR; return saw(f, n, 380+700*v*np.clip(t/.22, 0, 1)*np.exp(-t/1.6), .8, 3500, vib=.004)*env(n, .09, 1.6, .5, .25, n/SR*.72)
def lead(f, n, v=1): t = np.arange(n)/SR; return sum(saw(f*(1+d), n, 600+2000*(1-np.exp(-t/.06))*np.exp(-t/1.1), 1.2, 7000, vib=.005) for d in (-.0035, .0035))*.6*env(n, .02, 1.0, .6, .15, n/SR*.7)
VOW = dict(ah=((700, 110), (1100, 130), (2500, 220)), oo=((300, 90), (640, 90), (2300, 200)))
def choir(f, n, vow='oo'):                                                # throats: a saw through two or three resonances, each singer a little late and a little flat
    t = np.arange(n)/SR; y = np.zeros(n)
    for d in rs.normal(0, .0035, 3):
        ph = 2*np.pi*np.cumsum(f*(1+d)*(1+.003*np.sin(2*np.pi*rs.uniform(4.2, 5.6)*t+rs.uniform(0, 6))))/SR+rs.uniform(0, 6)
        for k in range(1, int(3200/f)+1): h = k*f; y += np.sin(k*ph)*(sum(g/(1+((h-c)/b)**2) for (c, b), g in zip(VOW[vow], (1, .5, .16) if vow == 'ah' else (1, .22, .06)))+.04)/k**.35
    return y*.33
def noise(n, lo, hi): return filt(rs.normal(0, 1, n), lo, hi)
def cue(name, tonic, mode, st, tune, pad, bass, drums, wet=(2.4, 3800, .55), arp=None, tuneoct=0, tunegain=.16, late=(3, 6), padgain=.07, lohi=(48, 68), extra=None, roots=ROOT):
    K = Key(tonic, mode); A = Loop(st, 16); B = Loop(st, 16); bar = 16*st; ch = voices(K, roots, *lohi)
    for b, v in enumerate(ch):                                            # pads
        n = int(bar*1.12); t = np.arange(n)/SR; sw = np.sin(np.pi*np.clip(t/(bar/SR), 0, 1))**2
        for i, m in enumerate(v):
            if pad == 'saw':
                for dt in (-.0045, .0038): A.put('pad', b*bar, saw(hz(m)*(1+dt), n, 360+420*sw, .8, 4200)*env(n, .7, 9, 1, .4, bar/SR*.98), padgain, (-.7, .7, -.35, .35)[i])
            elif pad in VOW: A.put('pad', b*bar, choir(hz(m), n, pad)*env(n, .9, 9, 1, .45, bar/SR*.96), padgain*.62, (-.65, .65, -.3, .3)[i])
            else: A.put('pad', b*bar, sum(np.sin(2*np.pi*hz(m)*q*t+rs.uniform(0, 6))*g for q, g in ((1, 1), (2.003, .30), (3.01, .10), (.5, .25)))*env(n, 1.2, 9, 1, .5, bar/SR*.95), padgain*.8, (-.7, .7, -.35, .35)[i])
    for b, s, d in TUNE: n = int((2.2 if tune in (bell, sonar) else 1.6)*SR if tune is not horn else 7*st); A.put('tune', (b*16+s)*st, tune(hz(K(d, tuneoct)), n, rs.uniform(.8, 1)), tunegain, .25*np.sin(b*1.7))
    bass(B, K, st, roots); drums(B, st)
    if arp: arp(B, K, st, ch)
    if extra: extra(A, B, K, st)
    tn = A.bus('tune'); tn = tn+np.roll(tn, late[0]*st, 1)[::-1]*.34+np.roll(tn, late[1]*st, 1)*.18; pd = chorus(A.bus('pad'), A.n); air = A.bus('air'); w = verb(pd*.5+tn*.8+air*.4, wet[0], wet[1]); a = pd+tn+air+w*wet[2]
    e = np.ones(B.n); [e.__setitem__((np.arange(int(.22*SR))+k*4*st) % B.n, e[(np.arange(int(.22*SR))+k*4*st) % B.n]*(1-.3*np.exp(-np.arange(int(.22*SR))/SR/.07))) for k in range(64)]
    ar = B.bus('arp'); ar = chorus(ar, B.n)+np.roll(ar, 3*st, 1)[::-1]*.3; bb = B.bus('bass')*e*.9+B.bus('kick')*.9+(gate(B, 'snare')*.55 if np.any(B.bus('snare')) else 0)+(gate(B, 'tom', .26)*.7 if np.any(B.bus('tom')) else 0)+B.bus('hat')*1.1+ar*.8+B.bus('fx'); bb = bb+verb(B.bus('kick')*.12+ar*.5+B.bus('fx')*.5, wet[0]*.7, wet[1])*.3
    a = filt(a, 60, None, 1); bb = filt(bb, 38, None, 1); a = a/np.sqrt((a**2).mean())*.115; bb = bb/np.sqrt((bb**2).mean())*.125
    a = tape(a/1.5, A.n, .0010); bb = tape(bb/1.5, B.n, .0004)            # wow and flutter, the same for both: they are on one tape
    return a, bb
def write(name, x):
    k = int(.25*SR); p = np.abs(x).max(); x = x/p*.8 if p > .8 else x; y = np.concatenate([x[:, -k:], x, x[:, :k]], 1); q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', f'sounds/{name}.mp3'], stdin=subprocess.PIPE); q.communicate((np.clip(y.T, -1, 1)*32767).astype('<i2').tobytes())
    m = x.mean(0); F = np.fft.rfftfreq(len(m), 1/SR); S = np.abs(np.fft.rfft(m))**2; tot = S.sum(); print(f'{name:16s} {x.shape[1]/SR:5.1f} s  rms {np.sqrt((x**2).mean()):.3f} peak {p:.2f}  <120 {10*np.log10(S[F < 120].sum()/tot):.1f}  120-500 {10*np.log10(S[(F >= 120)&(F < 500)].sum()/tot):.1f}  500-2k {10*np.log10(S[(F >= 500)&(F < 2000)].sum()/tot):.1f}  >2k {10*np.log10(S[F >= 2000].sum()/tot):.1f} dB')
# ---- basses and drums
def pulse(pat, o=-2, cut=(240, 900), g=.5, q=2.2):
    def f(B, K, st, roots):
        for b, r in enumerate(roots):
            for s, (a, oc) in enumerate(pat):
                if not a: continue
                m = K(r, o); m -= 12 if m > 45 else 0; n = int(st*1.3); t = np.arange(n)/SR; h = hz(m+12*oc); B.put('bass', (b*16+s)*st, (saw(h, n, cut[0]+cut[1]*a*np.exp(-t/.06), q, ph=0)+.6*saw(h*1.004, n, cut[0]+cut[1]*a*np.exp(-t/.06), q)+.3*np.sin(2*np.pi*h*t))*env(n, .002, .12, .35, .02, st/SR*.75), a*g)
    return f
def drone(o=-2, g=.4, cut=170):
    def f(B, K, st, roots):
        for b, r in enumerate(roots): m = K(r, o); m -= 12 if m > 43 else 0; n = int(17*st); t = np.arange(n)/SR; h = hz(m); B.put('bass', b*16*st, (np.sin(2*np.pi*h*t)+.5*saw(h*1.003, n, cut+90*np.sin(np.pi*t/(n/SR))**2, 1.2))*env(n, .25, 6, .8, .3, 15.4*st/SR), g)
    return f
def kit(**p):                                                             # kick='x...x...' etc: x loud, o soft
    def f(B, st):
        for k, rows in p.items():
            rows = rows if isinstance(rows, list) else [rows]
            for b in range(16):
                r = rows[b % len(rows)]
                for s, c in enumerate(r):
                    if c == '.': continue
                    g = {'x': 1, 'o': .5, '-': .25}[c]; bus, kd, pan, lv = dict(kick=('kick', 'kick', 0, 1), snare=('snare', 'snare', .05, .6), hat=('hat', 'hat', .3 if s % 2 else -.3, .13), t1=('tom', '196', -.4, .8), t2=('tom', '147', -.1, .8), t3=('tom', '110', .2, .8), t4=('tom', '82', .5, .8), crash=('hat', 'crash', 0, .2))[k]; B.put(bus, (b*16+s)*st, D[kd], g*lv, pan)
    return f
def arps(deg, g=.07, br=2600, o=1, sq=1):
    def f(B, K, st, ch):
        for b, v in enumerate(ch):
            for s in range(16):
                d = deg[s % len(deg)]
                if d is None: continue
                h = hz(v[d % 4]+12*(o+d//4)); n = int(.3*SR); t = np.arange(n)/SR; B.put('arp', (b*16+s)*st, saw(h, n, 700+br*np.exp(-t/.05), 1.5, 8000, sq=sq)*env(n, .002, .08, .1, .05, .1), g*(1.25 if s % 4 == 0 else .85), .5 if s % 2 else -.5)
    return f
def roll(B, bars, st, g=.18):                                             # a field drum, sticks bouncing
    for b in bars:
        for i in range(48): B.put('hat', (b*16+i/3)*st+rs.integers(-60, 60), noise(int(.09*SR), 500, 7000)*np.exp(-np.arange(int(.09*SR))/SR/.022), g*(.35+.65*(i/47))*(1.25 if i % 6 == 0 else .8), .1)
def cues():
    P8 = [(1, 0), (0, 0), (.6, 0), (0, 0), (.85, 0), (0, 0), (.6, 0), (.5, 1)]*2; P16 = [(1, 0), (.42, 0), (.62, 0), (.42, 0), (.9, 0), (.42, 0), (.62, 0), (.8, 1), (1, 0), (.42, 0), (.62, 0), (.42, 0), (.9, 0), (.5, 0), (.75, 1), (.6, 0)]
    # Mayflower Beach: D minor, the pulse of the old house cue
    yield 'beach', lambda: cue('beach', 62, 'minor', 6360, bell, 'saw', pulse(P16), kit(kick='x......ox.......', snare=['................']*4+['....x.......x...']*4, hat=['x.o.x.o.x.o.x.o.', 'x-o-x-o-x-o-x-o-'], t1=['................']*7+['........x.......'], t3=['................']*7+['...........x....'], t4=['................']*7+['.............xx.']))
    # East Sandwich: C dorian, plucked strings and a field drum, a town two hundred years older than the war
    yield 'sandwich', lambda: cue('sandwich', 60, 'dorian', 7190, lambda f, n, v=1: pluck(f, n, v, 1.5), 'oo', pulse([(1, 0), (0, 0), (0, 0), (.5, 0), (.7, 0), (0, 0), (.5, 1), (0, 0)]*2, cut=(200, 560), g=.45), lambda B, st: (kit(kick='x.....x.x.......', t2=['....o.......o...', '....o.......o.o.'], hat='o---o---o---o---')(B, st), roll(B, (3, 7, 11, 15), st)), wet=(2.8, 4200, .6), tunegain=.19, tuneoct=0, arp=arps([0, None, 2, None, 1, None, 3, None], .05, 1500, 0, 0))
    # The Night Before: B minor, sonar and steel
    def hull(A, B, K, st):
        for b in (1, 6, 9, 14): n = int(3.2*SR); t = np.arange(n)/SR; f0 = rs.uniform(58, 92); A.put('air', (b*16+rs.integers(0, 12))*st, sum(np.sin(2*np.pi*np.cumsum(f0*k*(1+.05*np.sin(2*np.pi*.6*t+k)))/SR)/k*np.exp(-t/(1.6/k**.5)) for k in (1, 2.76, 5.4, 8.9))*np.clip(t/.05, 0, 1), .10, rs.uniform(-.6, .6))
        for b in range(16):
            for s in range(0, 16, 2): B.put('fx', (b*16+s)*st, noise(int(.16*SR), 70, 260)*np.exp(-np.arange(int(.16*SR))/SR/.05), .55 if s % 8 == 0 else .3)
    yield 'ship', lambda: cue('ship', 59, 'minor', 7875, sonar, 'glass', drone(), kit(kick='x.........o.....', t4=['..............o.', '................'], t3=['................', '......o.........']), wet=(4.2, 2600, .8), tunegain=.17, tuneoct=0, late=(4, 9), padgain=.075, lohi=(45, 65), extra=hull)
    # The Bomb: E phrygian and very slow, voices; nothing like a beat, only something very large walking
    def big(A, B, K, st):
        for b in range(0, 16, 2): n = int(2.6*SR); t = np.arange(n)/SR; B.put('fx', b*16*st, np.sin(2*np.pi*np.cumsum(30+34*np.exp(-t/.09))/SR)*np.exp(-t/.8)+.10*noise(n, 40, 400)*np.exp(-t/.5), 1.1)
        for b in range(16): n = int(17*st); t = np.arange(n)/SR; A.put('air', b*16*st, noise(n, 300, 1500)*np.sin(np.pi*t/(n/SR))**2, .035, .5 if b % 2 else -.5)
    yield 'bomb', lambda: cue('bomb', 64, 'phryg', 9900, horn, 'ah', drone(g=.5, cut=140), kit(t4=['x...............', '........o.......']), wet=(4.8, 3000, .9), tunegain=.10, tuneoct=-1, late=(4, 8), padgain=.085, lohi=(47, 68), extra=big)
    # The Port: F sharp minor and fast, a sequencer under the searchlights
    yield 'port', lambda: cue('port', 66, 'minor', 5702, lead, 'saw', pulse(P8, cut=(260, 1100)), kit(kick='x...x...x...x...', snare='....x.......x...', hat='..x...x...x...x-', crash=['x...............']+['................']*7, t1=['................']*7+['........xx......'], t2=['................']*7+['..........xx....'], t4=['................']*7+['............xx.x']), arp=arps([0, 2, 1, 3, 2, 4, 3, 1], .06), tunegain=.085, tuneoct=0, wet=(2.2, 5000, .5), lohi=(47, 67))
    # Ashland State Park: G mixolydian, a guitar in the woods; by the time it is quiet only the guitar is left
    def picks(A, B, K, st):
        ch = voices(K, ROOT, 47, 66)
        for b, v in enumerate(ch):
            for s, i in ((0, 0), (2, 2), (4, 1), (6, 3), (8, 2), (10, 1), (12, 3), (14, 2)): A.put('air', (b*16+s)*st+rs.integers(-200, 200), pluck(hz(v[i]), int(1.5*SR), 1, .8), .15*(1.15 if s % 8 == 0 else .85), (-.4, .1, .4, -.1)[i])
    yield 'ash', lambda: cue('ash', 67, 'mixo', 8704, lambda f, n, v=1: pluck(f, n, v, 1.2), 'glass', pulse([(1, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (.5, 0), (0, 0), (.7, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (.45, 1), (0, 0)], cut=(180, 420), g=.6), kit(kick='x.......o.......', t3=['......o.........', '..............o.'], hat='--o---o---o---o-'), wet=(2.6, 4600, .55), tunegain=.24, tuneoct=-1, padgain=.05, lohi=(48, 68), extra=picks)
    # The Battle of Boston: A minor, a march that has lost its band: horns, a choir, field drums, and the big bell of Park Street Church
    def toll(A, B, K, st):
        for b in (0, 2, 4, 6, 8, 10, 12, 14):
            n = int(7.5*SR); t = np.arange(n)/SR; f0 = hz(K(ROOT[b] % 7, -2 if K(ROOT[b] % 7, -1) > 60 else -1)); y = sum(g*np.sin(2*np.pi*f0*q*(1+rs.normal(0, .0008))*t+rs.uniform(0, 6))*np.exp(-t/d) for q, g, d in ((.5, .55, 5.5), (1, 1, 4.2), (1.19, .62, 3.0), (1.5, .30, 2.4), (2.0, .70, 2.0), (2.52, .26, 1.3), (3.01, .22, .9), (4.1, .14, .5), (5.4, .08, .3)))
            A.put('air', b*16*st, (y+noise(n, 900, 4200)*np.exp(-t/.012)*.35)*np.clip(t/.002, 0, 1)*np.clip((n/SR-t)/.4, 0, 1), .085, -.35 if b % 4 else .30)
    yield 'boston', lambda: cue('boston', 57, 'minor', 6930, horn, 'ah', pulse([(1, 0), (0, 0), (.42, 0), (0, 0), (.72, 0), (0, 0), (.42, 0), (.55, 1)]*2, cut=(170, 560), g=.5), lambda B, st: (kit(kick=['x.....x...x.....', 'x.....x...x..x..'], snare=['................']*8+['....x.......x...']*8, hat='o.-.o.-.o.-.o.-.', t2=['................']*7+['........x..x....'], t3=['................', '............o...'], t4=['..............oo', '................'], crash=['x...............']+['................']*7)(B, st), roll(B, (3, 7, 11, 15), st, .13)), wet=(4.0, 3100, .8), tunegain=.115, tuneoct=0, late=(3, 6), padgain=.078, lohi=(48, 68), extra=toll)
    # Watertown High: D minor and careful. A school clock, a double bass that walks on its toes, and somebody at the music room piano with one finger
    def clock(A, B, K, st):
        for b in range(16):
            for s in (0, 4, 8, 12): n = int(.05*SR); t = np.arange(n)/SR; f0 = 2350 if s % 8 == 0 else 1850; B.put('hat', (b*16+s)*st, (np.sin(2*np.pi*f0*t)*np.exp(-t/.004)+noise(n, 2500, 7000)*np.exp(-t/.0016)*.6+.4*np.sin(2*np.pi*310*t)*np.exp(-t/.010)), .20 if s % 8 == 0 else .14, .22)
            if b % 4 == 3: n = int(2.6*SR); t = np.arange(n)/SR; A.put('air', (b*16+8)*st, sum(g*np.sin(2*np.pi*f*t+i)*np.exp(-t/d) for i, (f, g, d) in enumerate(((842, 1, .9), (858, .7, .8), (1730, .4, .5), (2712, .25, .3))))*(np.exp(-t/.7))*np.clip(t/.25, 0, 1), .020, .55)
        ch = voices(K, ROOT, 38, 56)
        for b, v in enumerate(ch):
            for s, i, g in ((0, 0, 1), (6, 2, .6), (10, 1, .7), (14, 0, .45)): B.put('bass', (b*16+s)*st, pluck(hz(v[i]-(12 if v[i] > 50 else 0)), int(1.1*SR), 1, .7), .34*g)
    yield 'school', lambda: cue('school', 62, 'minor', 8268, bell, 'glass', drone(g=.22, cut=130), kit(kick=['x...............', 'x.........o.....'], t4=['................']*3+['............o.o.'], hat='................'), wet=(3.4, 3300, .75), tunegain=.15, tuneoct=0, late=(3, 6), padgain=.060, lohi=(47, 67), extra=clock)
    # Home Movie: E mixolydian, a wedding video from 1986. Glass bells, a sequencer, a snare with the gate shut on it; the one tape that is played the right way round
    def shine(A, B, K, st):
        for b in range(16):
            for s in (3, 7, 10, 14): n = int(1.4*SR); A.put('air', (b*16+s)*st, bell(hz(K((ROOT[b]+(0, 4, 7, 9)[s % 4]) % 14, 1)), n, .4), .028, (-.7, .7, -.4, .5)[s % 4])
    yield 'bridge', lambda: cue('bridge', 64, 'mixo', 5980, bell, 'saw', pulse(P8, cut=(230, 980), g=.46), kit(kick=['x..x..x.x..x..x.', 'x..x..x.x..xo...'], snare='....x.......x...', hat='x.o.x.o.x.o.x.o-', crash=['x...............']+['................']*7, t1=['................']*7+['........x.x.....'], t2=['................']*7+['...........x.x..'], t4=['................']*7+['..............xx']), arp=arps([0, 1, 2, 3, 2, 1, 4, 2], .055, 2300), tunegain=.15, tuneoct=0, wet=(3.0, 4800, .6), lohi=(49, 69), extra=shine)
if __name__ == '__main__':
    want = sys.argv[1:]; L = json.load(open('sounds/mu_len.json')) if os.path.exists('sounds/mu_len.json') else {}
    for id, f in cues():
        if want and id not in want: continue
        a, b = f(); write(f'mu_{id}_a', a); write(f'mu_{id}_b', b); L[id] = a.shape[1]/SR; json.dump(L, open('sounds/mu_len.json', 'w'))
