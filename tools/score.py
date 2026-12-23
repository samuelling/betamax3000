"""The game's three tape cues, written and played here: a pulse for the house, a lift for the ride, and an evening for the end. Additive saws, a moving filter, gated drums, chorus, and a
worn transport. All loop exactly: everything wraps round the end. usage: python3 tools/score.py   -> sounds/mu_stand.mp3, mu_ride.mp3, mu_home.mp3, reward.mp3"""
import subprocess, numpy as np
SR = 44100; rs = np.random.default_rng(1984); K = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(n): p = K[n[0]]+(1 if '#' in n else -1 if 'b' in n else 0); return 440*2**((p+12*(int(n[-1])+1)-69)/12)
def env(n, a, d, s, r, g):                                                # attack, decay to s, release r, after a gate of g seconds
    t = np.arange(n)/SR; e = np.where(t < a, t/a, s+(1-s)*np.exp(-(t-a)/d)); k = int(min(g, n/SR)*SR); q = np.ones(n); q[k:] = np.exp(-(t[k:]-t[k] if k < n else 0)/r) if k < n else 1; return e*q
def saw(f, n, cut, q=1.2, top=9000, ph=None, sq=0, vib=0, f0=None):       # harmonics one by one, each through the filter as it moves
    t = np.arange(n)/SR; fr = np.full(n, float(f)); 
    if f0: fr = f+(f0-f)*np.exp(-t/.035)
    if vib: fr = fr*(1+vib*np.clip((t-.25)/.35, 0, 1)*np.sin(2*np.pi*5.3*t))
    w = 2*np.pi*np.cumsum(fr)/SR+(rs.uniform(0, 6.28) if ph is None else ph); c = np.broadcast_to(cut, (n,)); y = np.zeros(n); cm = c.max()
    for k in range(1, int(min(top, cm*5)/f)+1):
        if sq and k % 2 == 0: continue
        x = k*f/c; g = 1/np.sqrt((1-x*x)**2+(x/q)**2); g = g/np.sqrt(1+(x*.6)**4); y += np.sin(k*w)/k*g
    return y
class Loop:
    def __init__(s, st, bars): s.st = st; s.n = st*16*bars; s.b = {}
    def bus(s, k): return s.b.setdefault(k, np.zeros((2, s.n)))
    def put(s, k, at, x, g=1., pan=0.):                                   # wraps round the end
        b = s.bus(k); i = (int(at)+np.arange(len(x))) % s.n; a = (pan+1)*np.pi/4; np.add.at(b[0], i, x*g*np.cos(a)*1.414); np.add.at(b[1], i, x*g*np.sin(a)*1.414)
def filt(x, lo=None, hi=None, o=2):                                       # zero-phase, circular
    F = np.fft.rfftfreq(x.shape[-1], 1/SR); H = np.ones(len(F)); 
    if hi: H = H/np.sqrt(1+(F/hi)**(2*o))
    if lo: H = H*(F/lo)**o/np.sqrt(1+(F/lo)**(2*o))
    return np.fft.irfft(np.fft.rfft(x)*H, x.shape[-1])
def verb(x, d, br, pre=.02):
    n = x.shape[-1]; o = []
    for c in range(2): m = min(n, int(d*3*SR)); ir = np.zeros(n); ir[:m] = rs.normal(0, 1, m)*np.exp(-np.arange(m)/SR/(d*.45)); ir = np.roll(filt(ir, 180, br), int(pre*SR)); ir /= np.sqrt((ir**2).sum()); o.append(np.fft.irfft(np.fft.rfft(x[c])*np.fft.rfft(ir), n))
    return np.array(o)
def wob(x, amt, cyc, ph=0):                                               # a delay that breathes a whole number of times round the loop
    n = x.shape[-1]; i = np.arange(n); d = sum(a*SR*np.sin(2*np.pi*c*i/n+p+ph) for a, c, p in zip(amt, cyc, (0, 1.3, 2.9, .7))); return np.array([np.interp((i-d) % n, np.arange(n+1), np.append(c, c[0])) for c in x])
def chorus(x, n): L = n/SR; a = wob(x, (.0021,), (round(.55*L),)); b = wob(x, (.0021,), (round(.55*L),), np.pi); return np.array([x[0]*.75+a[0]*.65, x[1]*.75+b[1]*.65])
def drum(kind):
    n = int(.6*SR); t = np.arange(n)/SR; nz = rs.normal(0, 1, n)
    if kind == 'kick': return np.sin(2*np.pi*np.cumsum(46+118*np.exp(-t/.022))/SR)*np.exp(-t/.13)+.25*nz*np.exp(-t/.003)
    if kind == 'snare': return .75*np.sin(2*np.pi*np.cumsum(178+90*np.exp(-t/.02))/SR)*np.exp(-t/.09)+.8*filt(nz, 900, 9500)*np.exp(-t/.10)
    if kind == 'hat': return filt(nz, 7000, 15000)*np.exp(-t/.022)
    if kind == 'crash': n = int(2.4*SR); t = np.arange(n)/SR; return filt(rs.normal(0, 1, n), 2600, 13000)*np.exp(-t/.62)
    f = float(kind); return np.sin(2*np.pi*np.cumsum(f*(1+.55*np.exp(-t/.05)))/SR)*np.exp(-t/.17)+.12*filt(nz, 300, 3000)*np.exp(-t/.02)
D = {k: drum(k) for k in ('kick', 'snare', 'hat', 'crash', '196', '147', '110', '82')}
def gate(L, k, hold=.19):                                                 # the big room that shuts like a door
    b = L.bus(k); w = verb(b, .55, 6500, .006); e = np.zeros(L.n); lv = np.abs(b).max(0); on = np.nonzero(lv > lv.max()*.35)[0]; last = -SR
    for i in on:
        if i-last > SR*.09: e[np.arange(i, i+int(hold*SR)) % L.n] = 1; last = i
    k = np.exp(-np.arange(L.n)/SR/.012); k /= k.sum(); return b+w*1.05*np.fft.irfft(np.fft.rfft(e)*np.fft.rfft(k), L.n)
def tape(x, n, hiss=.0016):                                               # wow, flutter, warmth, a lid on the top
    L = n/SR; x = wob(x, (.00070, .00042, .00007), (round(.45*L), round(1.07*L), round(7.3*L))); x = np.tanh(x*1.5)/np.tanh(1.5); return filt(x, 34, 11500, 3)+filt(rs.normal(0, 1, x.shape), 2500, 9000)*hiss
def out(name, x, pad=.25, q=5):
    x = x/np.abs(x).max()*.86; k = int(pad*SR); y = np.concatenate([x[:, -k:], x, x[:, :k]], 1) if pad else x; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{name}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(y.T, -1, 1)*32767).astype('<i2').tobytes()); m = x.mean(0); F = np.fft.rfftfreq(len(m), 1/SR); P = np.abs(np.fft.rfft(m))**2; bd = [(20, 120), (120, 500), (500, 2000), (2000, 8000)]; print(name, f'{x.shape[1]/SR:.6f} s', 'rms %.3f' % np.sqrt((x**2).mean()), 'bands dB', [round(10*np.log10(P[(F >= a) & (F < b)].sum()/P.sum()), 1) for a, b in bd], 'seam %.4f vs %.4f' % (np.abs(x[:, 0]-x[:, -1]).max(), np.abs(np.diff(x)).max()))
def stand():
    st = 6360; L = Loop(st, 16); roots = ['D', 'D', 'D', 'D', 'Bb', 'Bb', 'G', 'A', 'D', 'D', 'Bb', 'C', 'G', 'G', 'A', 'A']; acc = [1, .42, .62, .42, .9, .42, .62, .8, 1, .42, .62, .42, .9, .5, .75, .6]; octv = [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0]
    for b, r in enumerate(roots):
        lift = 1+.9*(b/15); o = 2 if r in ('D', 'C') else 1
        for s in range(16):
            n = int(st*1.25); t = np.arange(n)/SR; a = acc[s]; f = hz(f'{r}{o+octv[s]}'); cut = 260+(780+900*a)*lift*np.exp(-t/.06); x = (saw(f, n, cut, 2.4, ph=0)+.7*saw(f*1.004, n, cut, 2.4)+.18*np.sin(2*np.pi*f*t))*env(n, .002, .12, .35, .02, st/SR*.72); L.put('bass', (b*16+s)*st, x, a*.5)
    ch = [(0, 4, ['D3', 'A3', 'E4', 'F4']), (4, 2, ['Bb2', 'F3', 'A3', 'D4']), (6, 1, ['G2', 'D3', 'Bb3', 'F4']), (7, 1, ['A2', 'E3', 'D4', 'E4']), (8, 2, ['D3', 'A3', 'F4', 'A4']), (10, 1, ['Bb2', 'F3', 'D4', 'A4']), (11, 1, ['C3', 'G3', 'E4', 'G4']), (12, 2, ['G2', 'D3', 'Bb3', 'A4']), (14, 1, ['A2', 'E3', 'D4', 'G4']), (15, 1, ['A2', 'E3', 'C#4', 'G4'])]
    for b, l, ns in ch:
        n = int(l*16*st+.5*SR); t = np.arange(n)/SR; cut = 420+520*np.sin(np.pi*np.clip(t/(l*16*st/SR), 0, 1))**2*(1+.5*b/15)
        for i, nn in enumerate(ns):
            for dt in (-.0045, .0038): L.put('pad', b*16*st, saw(hz(nn)*(1+dt), n, cut, .9, 5200)*env(n, .5, 9, 1, .28, l*16*st/SR), .11, (-.7, .7, -.35, .35)[i])
    pat = ['D5', None, 'A4', 'D5', None, 'E5', 'F5', None, 'E5', None, 'C5', 'D5', None, 'A4', None, None]; mv = {'Bb': {'C5': 'Bb4', 'E5': 'D5'}, 'C': {'D5': 'E5', 'A4': 'G4', 'F5': 'G5'}, 'G': {'A4': 'Bb4', 'C5': 'Bb4', 'E5': 'D5'}, 'A': {'D5': 'C#5', 'F5': 'E5', 'C5': 'C#5'}}
    for b in range(8, 16):
        for s, nn in enumerate(pat):
            if nn: nn = mv.get(roots[b], {}).get(nn, nn); n = int(.7*SR); t = np.arange(n)/SR; f = hz(nn); x = (np.sin(2*np.pi*f*t+1.6*np.exp(-t/.10)*np.sin(2*np.pi*f*3.003*t))+.3*np.sin(2*np.pi*f*2*t)*np.exp(-t/.08))*np.exp(-t/.21)*np.clip(t/.002, 0, 1); L.put('bell', (b*16+s)*st, x, .13, .45 if s % 2 else -.45)
    for b in range(16):
        L.put('kick', b*16*st, D['kick'], 1); L.put('kick', (b*16+8)*st, D['kick'], .85); L.put('kick', (b*16+7)*st, D['kick'], .35)
        if b >= 8:
            for s in (4, 12): L.put('kick', (b*16+s)*st, D['kick'], .7); L.put('snare', (b*16+s)*st, D['snare'], .62)
            for s in range(2, 16, 4): L.put('hat', (b*16+s)*st, D['hat'], .16, .3)
        for s in range(0, 16, 2 if b < 8 else 1): L.put('hat', (b*16+s)*st, D['hat'], (.05, .09)[b >= 8]*(1 if s % 4 == 0 else .55), -.35)
    for i, (s, k) in enumerate([(248, '196'), (250, '147'), (251, '147'), (252, '110'), (254, '82'), (255, '82'), (124, '110'), (126, '82')]): L.put('tom', s*st, D[k], .8, (-.5, -.2, -.1, .2, .5, .5, .1, .4)[i])
    e = np.ones(L.n)
    for b in range(64): i = (np.arange(int(.22*SR))+b*4*st) % L.n; e[i] *= 1-.38*np.exp(-np.arange(len(i))/SR/.07) if (b % 2 == 0 or b >= 32) else 1
    pad = chorus(L.bus('pad'), L.n); bell = L.bus('bell'); dl = np.roll(bell, 3*st, 1)[::-1]*.42+np.roll(bell, 6*st, 1)*.2; bell = bell+dl; wet = verb(pad*.5+bell*.8, 2.2, 4200)
    x = L.bus('bass')*e*.92+pad*e*.72+bell+wet*.55+L.bus('kick')*.95+gate(L, 'snare')*.62+gate(L, 'tom', .26)*.7+L.bus('hat')*1.5; x = filt(x, 62, None, 1); x = x/np.abs(x).max()*1.25; out('mu_stand', tape(x, L.n))
def ride():
    st = 5906; L = Loop(st, 16); roots = ['D', 'D', 'B', 'B', 'G', 'G', 'A', 'A', 'D', 'F#', 'B', 'G', 'E', 'G', 'A', 'A']; CH = {'D': ['D3', 'A3', 'F#4', 'A4'], 'B': ['B2', 'F#3', 'D4', 'A4'], 'G': ['G2', 'D3', 'B3', 'A4'], 'A': ['A2', 'E3', 'C#4', 'A4'], 'F#': ['F#2', 'C#3', 'A3', 'E4'], 'E': ['E3', 'B3', 'D4', 'G4']}
    for b, r in enumerate(roots):
        o = 2 if r in ('D', 'E') else 1
        for s in range(0, 16, 2):
            n = int(st*2.3); t = np.arange(n)/SR; up = 1 if s % 4 == 2 else 0; f = hz(f'{r}{o+up}'); cut = 220+(1500 if up else 1150)*np.exp(-t/.075); x = (saw(f, n, cut, 1.7, ph=0)+.8*saw(f*1.005, n, cut, 1.7)+.6*np.sin(2*np.pi*f*t))*env(n, .002, .2, .45, .02, st*2/SR*.66); L.put('bass', (b*16+s)*st, x, .5 if s % 4 == 0 else .42)
        n = int(16*st+.35*SR); t = np.arange(n)/SR; c = 900+1300*np.sin(np.pi*np.clip(t/(16*st/SR), 0, 1))
        for i, nn in enumerate(CH[r]):
            for dt in (-.005, .0004, .0052): L.put('pad', b*16*st, saw(hz(nn)*(1+dt), n, c, .9, 7000)*env(n, .09, 3, .8, .16, 16*st/SR), .085, (-.75, .75, -.4, .4)[i])
        arp = [CH[r][i] for i in (1, 2, 3, 2, 1, 3, 2, 3)]
        for s in range(16): nn = arp[s % 8]; f = hz(nn)*2; n = int(.32*SR); t = np.arange(n)/SR; L.put('arp', (b*16+s)*st, saw(f, n, 900+3200*np.exp(-t/.05), 1.5, 9000, sq=1)*env(n, .002, .07, .1, .04, .1), .075*(1.25 if s % 4 == 0 else .85), .55 if s % 2 else -.55)
    tune = [(0, 4, 'A4'), (4, 10, 'D5'), (14, 2, 'E5'), (16, 12, 'F#5'), (28, 4, 'E5'), (32, 4, 'D5'), (36, 10, 'F#5'), (46, 2, 'G5'), (48, 15, 'A5'), (64, 6, 'B5'), (70, 6, 'A5'), (76, 4, 'G5'), (80, 6, 'A5'), (86, 6, 'G5'), (92, 4, 'D5'), (96, 12, 'E5'), (108, 4, 'D5'), (112, 8, 'C#5'), (120, 7, 'E5'), (128, 4, 'A4'), (132, 10, 'D5'), (142, 2, 'E5'), (144, 12, 'F#5'), (156, 4, 'A5'), (160, 8, 'B5'), (168, 4, 'A5'), (172, 4, 'F#5'), (176, 15, 'G5'), (192, 6, 'G5'), (198, 6, 'F#5'), (204, 4, 'E5'), (208, 6, 'D5'), (214, 6, 'E5'), (220, 4, 'G5'), (224, 15, 'A5'), (240, 13, 'E5')]; pv = None
    for s, l, nn in tune:
        f = hz(nn); g = l*st/SR; n = int((g+.3)*SR); t = np.arange(n)/SR; cut = 700+2900*(1-np.exp(-t/.05))*(.55+.45*np.exp(-t/.5)); x = sum(saw(f*(1+d), n, cut, 1.3, 8000, vib=.0062, f0=pv and pv*(1+d)) for d in (-.0034, .0036))+.35*saw(f/2, n, cut*.7, 1.1, 4000, sq=1); L.put('lead', s*st, x*env(n, .018, .8, .72, .09, g*.94), .20); pv = f
    for b in range(16):
        for s in (0, 4, 8, 12): L.put('kick', (b*16+s)*st, D['kick'], 1)
        for s in (4, 12): L.put('snare', (b*16+s)*st, D['snare'], .95)
        for s in range(16): L.put('hat', (b*16+s)*st, D['hat'], .13 if s % 4 == 2 else .06, .3 if s % 2 else -.3)
    for s in (0, 128): L.put('hat', s*st, D['crash'], .20)
    for i, (s, k) in enumerate([(120, '196'), (122, '147'), (124, '110'), (126, '82'), (246, '196'), (248, '196'), (249, '147'), (250, '147'), (252, '110'), (253, '110'), (254, '82'), (255, '82')]): L.put('tom', s*st, D[k], .85, -.5+(i % 4)*.33)
    e = np.ones(L.n)
    for b in range(64): i = (np.arange(int(.25*SR))+b*4*st) % L.n; e[i] *= 1-.45*np.exp(-np.arange(len(i))/SR/.08)
    pad = chorus(L.bus('pad'), L.n); ld = L.bus('lead'); ld = ld+np.roll(ld, 3*st, 1)[::-1]*.26+np.roll(ld, 6*st, 1)*.13; arp = chorus(L.bus('arp'), L.n); arp = arp+np.roll(arp, 3*st, 1)[::-1]*.35; wet = verb(pad*.45+ld*.8+arp*.5, 2.4, 5200)
    x = L.bus('bass')*e*.85+pad*e*.70+arp*.8+ld*.95+wet*.5+L.bus('kick')*.85+gate(L, 'snare')*.62+gate(L, 'tom', .25)*.7+L.bus('hat')*.9; x = filt(x, 55, None, 1); x = x/np.abs(x).max()*1.25; out('mu_ride', tape(x, L.n))
def reward():
    n = int(1.0*SR); b = np.zeros((2, n))
    for at, nn, g in ((0, 'D5', .8), (.085, 'A5', 1), (.085, 'D6', .35)):
        m = n-int(at*SR); t = np.arange(m)/SR
        for d, p in ((-.004, 0), (.004, 1)): b[p, int(at*SR):] += saw(hz(nn)*(1+d), m, 900+4200*np.exp(-t/.09), 1.3)*env(m, .003, .16, .22, .13, .22)*g
    x = b+verb(b, .5, 5000)*.35; x = wob(x, (.0009, .0001), (1, 8)); x *= np.clip((n-np.arange(n))/SR/.15, 0, 1); out('reward', np.tanh(x*.9), 0)
def ep(f, n, v=1.):                                                       # an electric piano, a little out of true
    t = np.arange(n)/SR; m = np.sin(2*np.pi*f*1.0015*t)*(.95*v*np.exp(-t/.55)+.12); x = np.sin(2*np.pi*f*t+m)*np.exp(-t/(2.6 if f < 300 else 1.7))+.10*v*np.sin(2*np.pi*f*13.97*t)*np.exp(-t/.045)+.16*np.sin(2*np.pi*f*2.003*t)*np.exp(-t/.7); return x*np.clip(t/.004, 0, 1)*np.clip((n/SR-t)/.25, 0, 1)
def home():                                                               # for the evening nobody answers: slow, major, one borrowed chord near the end
    st = 10336; L = Loop(st, 16); ch = [('D2', 'F#3 A3 C#4 E4'), ('D2', 'A3 C#4 E4 F#4'), ('B1', 'F#3 A3 D4 E4'), ('B1', 'A3 D4 F#4 A4'), ('G1', 'D3 B3 D4 F#4'), ('G1', 'B3 D4 F#4 A4'), ('A1', 'E3 G3 B3 D4'), ('A1', 'G3 A3 D4 E4'), ('F#1', 'E3 A3 C#4 E4'), ('B1', 'D3 A3 C#4 F#4'), ('E2', 'G3 B3 D4 F#4'), ('A1', 'G3 B3 D4 E4'), ('G1', 'D3 B3 D4 F#4'), ('G1', 'D3 Bb3 D4 E4'), ('D2', 'A3 D4 E4 F#4'), ('A1', 'G3 A3 D4 E4')]
    pat = [(0, 0), (3, 1), (6, 2), (8, 3), (11, 2), (14, 1)]
    for b, (r, c) in enumerate(ch):
        c = c.split(); n = int(18*st); t = np.arange(n)/SR; f = hz(r); L.put('bass', b*16*st, (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t/.8)+.12*np.sin(6*np.pi*f*t)*np.exp(-t/.4))*env(n, .02, 1.6, .45, .35, 14.5*st/SR), .42)
        for i, nn in enumerate(c):
            for dt in (-.004, .0035): L.put('pad', b*16*st, saw(hz(nn)*(1+dt), n, 380+260*np.sin(np.pi*np.clip(t/(16*st/SR), 0, 1))**2, .7, 3200)*env(n, 1.3, 9, 1, .7, 15.4*st/SR), .055, (-.75, .75, -.4, .4)[i])
        for k, (s, j) in enumerate(pat): L.put('keys', (b*16+s)*st+rs.integers(-420, 420), ep(hz(c[j]), int(2.8*SR), rs.uniform(.55, .85)*(1 if k == 0 else .8)), .145*(1 if k == 0 else .74), (-.35, -.1, .15, .4)[j])
    mel = '0 0 A4 0 6 C#5 0 10 D5 1 0 F#5 1 8 E5 2 4 D5 2 10 C#5 3 0 D5 3 8 A4 4 0 B4 4 6 D5 4 10 E5 5 0 F#5 5 8 A5 6 0 G5 6 8 F#5 7 0 E5 8 4 C#5 8 10 E5 9 0 F#5 9 8 D5 10 0 G5 10 6 F#5 10 10 D5 11 0 E5 12 0 D5 12 6 B4 12 10 D5 13 0 Bb4 13 8 D5 14 0 A4 14 8 F#4'.split()
    for k in range(0, len(mel), 3): b, s, nn = int(mel[k]), int(mel[k+1]), mel[k+2]; L.put('tune', (b*16+s)*st+rs.integers(-300, 500), ep(hz(nn), int(3.4*SR), rs.uniform(.75, 1.)), .20, .08)
    tune = L.bus('tune'); dl = np.roll(tune, 6*st, 1)[::-1]*.30+np.roll(tune, 12*st, 1)*.14; keys = L.bus('keys'); trem = 1+.10*np.sin(2*np.pi*round(4.6*L.n/SR)*np.arange(L.n)/L.n)*np.array([[1], [-1]]); pad = chorus(L.bus('pad'), L.n); dry = (keys+tune)*trem+dl; wet = verb(pad*.5+dry*.8, 3.0, 3600)
    x = L.bus('bass')*.85+pad+dry+wet*.62; x = filt(x, 48, None, 1); x = wob(x, (.0011, .0006), (round(.31*L.n/SR), round(.83*L.n/SR))); x = x/np.abs(x).max()*1.05; out('mu_home', tape(x, L.n, .0022))
if __name__ == '__main__': reward(); stand(); ride(); home()
