"""The sounds of the last bus (src/ms/bus.js), all of them worked out here: a six-cylinder diesel with no electronics in it, tyres, loose window frames, a door on a lever, a horn, the relay of the red lights,
a wall full of clocks, and the front of the wave while it is still on its way. Loops are periodic over all but .12 s of their length (audio.js, loop2).   usage: python3 tools/bus.py [name …]"""
import sys, subprocess, numpy as np
SR = 44100; rs = np.random.default_rng(14); TAU = 2*np.pi
def save(n, x, peak=.85, q='5'):
    x = np.asarray(x, float); x = x/(np.abs(x).max()+1e-9)*peak; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', q, f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); print(f'{n:14s} {len(x)/SR:5.2f} s   rms {20*np.log10(np.sqrt((x*x).mean())+1e-9):6.1f} dB')
def loop(n, x, **k): save(n, np.concatenate([x, x[:int(.12*SR)]]), **k)                     # x is one period
def circ(x, H):                                                                            # filtered round the corner, so that the end meets the beginning
    f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)*H(f), len(x))
bp = lambda a, b, n=2: (lambda f: 1/np.sqrt(1+(a/np.maximum(f, 1e-3))**(2*n))/np.sqrt(1+(f/b)**(2*n)))
lp = lambda b, n=2: (lambda f: 1/np.sqrt(1+(f/b)**(2*n)))
res = lambda c, q, g=1.: (lambda f: g/np.sqrt(1+(q*(f/c-c/np.maximum(f, 1e-3)))**2))
noise = lambda n: rs.normal(0, 1, n)
def add(y, i, h):                                                                          # something short, at i, round the corner
    i = int(i) % len(y); m = min(len(h), len(y)-i); y[i:i+m] += h[:m]
    if m < len(h): y[:len(h)-m] += h[m:]
def ring(fs, ds, gs, T):                                                                   # struck metal: a few modes that die away
    t = np.arange(int(T*SR))/SR; return sum(g*np.sin(TAU*f*t+rs.uniform(0, 6))*np.exp(-t/d) for f, d, g in zip(fs, ds, gs))
# ---------------------------------------------------------------- the engine
def engine(rpm, T, clat, roar, whine):
    cyc = 120/rpm; N = round(T/cyc); n = int(N*cyc*SR); y = np.zeros(n); k = np.zeros(n); amp = [1, .82, 1.1, .93, .76, 1.04]; dt = [0, .004, -.003, .002, -.005, .001]
    for c in range(N):
        w = 1+.05*rs.normal()
        for i in range(6):
            at = (c+i/6+dt[i]*.6)*cyc*SR+rs.normal(0, 14); a = amp[i]*w*(1+.10*rs.normal()); t = np.arange(int(.075*SR))/SR; f0 = 58+rpm*.012
            add(y, at, a*(np.sin(TAU*(f0*t+30*np.exp(-t*60)/60*(-1)))*np.exp(-t*46)+.55*np.sin(TAU*f0*2.1*t)*np.exp(-t*70)))            # the push
            m = int(.018*SR); add(k, at+.0012*SR, a*noise(m)*np.exp(-np.arange(m)/SR*340))                                          # and the knock of it: what makes a diesel a diesel
            m = int(.006*SR); add(k, at-.0040*SR, .35*noise(m)*np.exp(-np.arange(m)/SR*900))
    ex = circ(y, lambda f: res(78, 1.1, 1.)(f)+res(152, 2.0, .8)(f)+res(236, 2.2, .45)(f)+.10*lp(900)(f)); kn = circ(k, lambda f: res(1150, 1.6, .9)(f)+res(2350, 1.8, .8)(f)+res(3900, 2.4, .42)(f)); ex /= np.abs(ex).max(); kn /= np.abs(kn).max()
    e = circ(np.abs(y), lp(rpm/60*3*1.6)); e = .35+.65*e/e.max(); air = circ(noise(n), lambda f: bp(120, 620)(f)); air = air/air.std()*.20*e; t = np.arange(n)/SR; g = 0
    for h, a in ((11, .5), (17, 1.), (34, .35), (51, .18)): fr = round(rpm/60*h*n/SR)*SR/n; g = g+a*np.sin(TAU*fr*t+.7*np.sin(TAU*round(3*n/SR)*SR/n*t))
    return ex+clat*kn+roar*air+whine*g*.02
def bus_idle(): x = engine(650, 5.6, .98, .75, .3); n = len(x); t = np.arange(n)/n; loop('bus_idle', x*(1+.07*np.sin(TAU*3*t)+.05*np.sin(TAU*7*t+1)), peak=.80)
def bus_run(): x = engine(1500, 5.0, .74, 2.2, 1.6); loop('bus_run', np.tanh(x*1.25), peak=.80)
def bus_off():                                                                             # the key: it shakes itself, turns over a few more times, and that was that
    T = 1.9; n = int(T*SR); y = np.zeros(n+SR); k = np.zeros(n+SR); at = 0.; r = 650.; i = 0
    while r > 90 and at < 1.25: a = (r/650)**.7*(1+.25*rs.normal()); t = np.arange(int(.09*SR))/SR; add(y, at*SR, a*np.sin(TAU*(40+r*.03)*t)*np.exp(-t*34)); m = int(.02*SR); add(k, at*SR, a*.6*noise(m)*np.exp(-np.arange(m)/SR*280)); at += 120/r/6; r *= .955 if i > 5 else .985; i += 1
    y = circ(y, lambda f: res(70, .9)(f)+.5*res(140, 2)(f)); k = circ(k, lambda f: res(1050, 1.5)(f)+.5*res(2300, 2)(f)); x = y/np.abs(y).max()+.4*k/np.abs(k).max(); h = ring([88, 141, 310, 720], [.16, .10, .07, .04], [1, .6, .35, .2], .5); add(x, (at+.02)*SR, h*.7); key = ring([2600, 4100, 6200], [.012, .010, .006], [1, .6, .4], .06); add(x, 0, key*.25); x = x[:n]; x[-4000:] *= np.linspace(1, 0, 4000); save('bus_off', x)
# ---------------------------------------------------------------- the road, and everything that is loose
def bus_roll(): n = int(6*SR); x = circ(noise(n), lambda f: (40/np.maximum(f, 40))**.6*bp(45, 1500, 1)(f)+.5*res(210, 1.2)(f)+.35*res(410, 2)(f)); e = circ(noise(n), lp(3)); x *= 1+.22*e/np.abs(e).max(); w = circ(noise(n), bp(900, 3400)); w = w/w.std()*x.std()*.16; loop('bus_roll', x+w)
def bus_rattle():
    n = int(6*SR); y = np.zeros(n); at = 0
    while at < n: at += rs.exponential(.055)*SR; f = rs.uniform(900, 4200); g = rs.uniform(.1, 1)**2; add(y, at, g*ring([f, f*1.52, f*2.31, f*3.4], [.022, .015, .010, .006], [1, .7, .5, .3], .08)); (rs.random() < .4) and add(y, at+rs.uniform(.008, .02)*SR, g*.6*ring([f*1.02, f*1.9], [.016, .010], [1, .5], .06))
    for _ in range(9): f = rs.uniform(260, 520); T = rs.uniform(.12, .3); m = int(T*SR); t = np.arange(m)/SR; add(y, rs.integers(0, n), .22*np.sin(TAU*np.cumsum(f*(1+.10*np.sin(TAU*rs.uniform(2, 6)*t)))/SR)*np.sin(np.pi*t/T)**2*(1+.5*np.sign(np.sin(TAU*f*.5*t))))
    loop('bus_rattle', circ(y, bp(240, 7000)))
def bus_brake():
    T = 1.15; n = int(T*SR); t = np.arange(n)/SR; f = 1720+60*np.sin(TAU*5.3*t)-160*t; sq = np.sin(TAU*np.cumsum(f)/SR)+.5*np.sin(TAU*np.cumsum(f*2.01)/SR); e = np.interp(t, [0, .08, .55, .72, T], [0, .8, 1, 0, 0]); rub = circ(noise(n), bp(300, 1500))*np.interp(t, [0, .05, .6, .75, T], [0, 1, .8, 0, 0]); hs = circ(noise(n), bp(1800, 9000))*np.interp(t, [0, .70, .715, .80, 1.12, T], [0, 0, 1, .55, .03, 0]); save('bus_brake', .10*sq*e*(1+.4*noise(n)*.2)+.32*rub+.42*hs)
# ---------------------------------------------------------------- what his right hand does
def clunk(fs, T=.22, k=1.): return k*(ring(fs, [.050, .035, .028, .018, .010], [1, .8, .6, .4, .3], T)+np.concatenate([noise(int(.004*SR))*np.linspace(1, 0, int(.004*SR))*.5, np.zeros(int(T*SR)-int(.004*SR))]))
def bus_lever():
    n = int(1.05*SR); y = np.zeros(n); add(y, .01*SR, clunk([410, 930, 1730, 3100, 5200], k=.45)); add(y, .30*SR, clunk([180, 390, 880, 1900, 3300], .3, .9)); add(y, .42*SR, clunk([240, 620, 1300, 2700, 4100], .22, .4)); t = np.arange(int(.34*SR))/SR; f = 640+260*np.sin(np.pi*t/.34); sq = np.sin(TAU*np.cumsum(f)/SR)*(.5+.5*np.sign(np.sin(TAU*np.cumsum(f*.25)/SR)))*np.sin(np.pi*t/.34)**1.5; add(y, .05*SR, sq*.09); r = circ(noise(n), bp(500, 2600))*np.interp(np.arange(n)/SR, [0, .06, .20, .42, .60, 1.05], [0, .1, .6, .5, 0, 0]); add(y, 0, r*.20); m = int(.09*SR); add(y, .46*SR, circ(noise(m), bp(90, 700))*np.exp(-np.arange(m)/SR*60)*1.4); save('bus_lever', y)
def horn(T):
    n = int(T*SR); t = np.arange(n)/SR; y = 0
    for f, a in ((349.5, 1.), (415.8, .9)):
        p = TAU*np.cumsum(f*(1+.012*np.exp(-t*50))+.7*np.sin(TAU*5.1*t))/SR; y = y+a*sum(np.sin(p*h+h*h*.3)*(1/h**.62)*np.exp(-((h*f-1900)/2300)**2) for h in range(1, 17))
    y = np.tanh(y*.8)*np.interp(t, [0, .018, .05, T-.05, T], [0, 1.05, 1, .95, 0]); return y
def bus_horn(): x = horn(.52); z = np.concatenate([x, np.zeros(int(.30*SR))]); d = np.zeros_like(z); [add(d, s*SR, np.concatenate([x*g, []])) for s, g in ((.11, .10), (.19, .06))]; save('bus_horn', z+circ(d, lp(1600))[:len(z)], peak=.8)
def bus_tick(): n = int(.77*SR); y = np.zeros(n); add(y, .02*SR, ring([1900, 3300, 5200], [.007, .005, .003], [1, .8, .5], .05)); add(y, .405*SR, ring([1500, 2700, 4600], [.008, .005, .003], [.8, .7, .4], .05)); loop('bus_tick', y, peak=.5)
def bus_bonk():                                                                            # a mailbox, and the post it stood on
    n = int(.9*SR); y = np.zeros(n); add(y, .004*SR, ring([212, 367, 548, 811, 1240, 1890, 2710], [.16, .13, .10, .08, .06, .04, .03], [1, .9, .8, .6, .5, .4, .3], .7)); m = int(.05*SR); add(y, 0, circ(noise(m), bp(200, 5000))*np.exp(-np.arange(m)/SR*90)*2.6); add(y, .012*SR, ring([95, 143, 260], [.06, .05, .03], [2.2, 1.4, .8], .3)); [add(y, (.20+i*.13)*SR, ring([330*(1+.1*i), 700, 1500], [.05, .04, .02], [.30, .2, .12], .2)*(.7**i)) for i in range(4)]; save('bus_bonk', y)
def bus_groan():                                                                           # the whole body of it, when something leans on it from outside
    T = 2.6; n = int(T*SR); t = np.arange(n)/SR; y = 0
    for f, a, s in ((61, 1., .3), (94, .8, .6), (147, .55, .2), (233, .35, .9)): p = TAU*np.cumsum(f*(1+.10*np.sin(TAU*.7*t+s*5)+.05*np.sin(TAU*2.3*t+s)))/SR; y = y+a*np.sin(p+1.6*np.sin(p*.5))*np.interp(t, [0, .15+s*.3, .9+s*.6, T], [0, 1, .5, 0])
    y = y+circ(noise(n), bp(300, 1800))*np.interp(t, [0, .3, 1.2, T], [0, .30, .10, 0])*(1+.8*np.sin(TAU*23*t)); save('bus_groan', y)
# ---------------------------------------------------------------- under the watch shop
def bus_clocks():
    n = int(12*SR); y = np.zeros(n)
    for i in range(13):
        k = int(rs.choice([12, 12, 15, 18, 20, 24, 24, 30, 48])); f = rs.uniform(900, 3600); g = rs.uniform(.12, 1.)*(1.2 if k < 16 else .7); o = rs.uniform(0, 1); lo = rs.uniform(160, 420)
        for j in range(k): at = (j+o)*n/k; q = 1 if j % 2 else .80; add(y, at, g*ring([f*q, f*1.9*q, f*2.7], [.007, .005, .003] if k < 20 else [.004, .003, .002], [1, .6, .4], .04)); add(y, at, g*(.35 if k < 20 else .08)*ring([lo*q, lo*2.3], [.022, .014], [1, .5], .08))
    r = np.zeros(int(.5*SR)); r[0] = 1; [r.__setitem__(int(a*SR), b) for a, b in ((.013, .32), (.029, .24), (.047, .15), (.083, .10))]; loop('bus_clocks', circ(np.fft.irfft(np.fft.rfft(y)*np.fft.rfft(np.concatenate([r, np.zeros(n-len(r))])), n), bp(120, 7000)), peak=.6)
# ---------------------------------------------------------------- it is on its way
def front_loop():
    n = int(8*SR); a = circ(noise(n), lambda f: (30/np.maximum(f, 30))**1.1*bp(18, 260, 2)(f)); b = circ(noise(n), bp(180, 1100)); c = circ(noise(n), bp(1400, 5200)); e = lambda k: 1+k*(lambda q: q/np.abs(q).max())(circ(noise(n), lp(2.2))); a /= a.std(); b /= b.std(); c /= c.std(); y = a*e(.45)+.34*b*e(.6)+.10*c*e(.8)
    for _ in range(26): m = int(rs.uniform(.05, .2)*SR); add(y, rs.integers(0, n), circ(noise(m), bp(60, 900))*np.exp(-np.arange(m)/SR*rs.uniform(18, 50))*rs.uniform(1.5, 5))    # what it breaks as it comes
    loop('front_loop', np.tanh(y*.34), peak=.9)
A = [f for n, f in list(globals().items()) if n.startswith(('bus_', 'front_')) and callable(f)]
if __name__ == '__main__': [f() for f in A if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
