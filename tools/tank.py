"""The sounds of the tank (src/drive), all of them worked out here: twelve cylinders idling and at work, links going over the sprocket, the motor of the turret, the big gun from the inside of your chest, the loader, the machine
gun beside it, a car that is driven over. Loops are periodic over all but .12 s of their length (audio.js, loop2).   usage: python3 tools/tank.py [name …]"""
import sys, subprocess, numpy as np
SR = 44100; rs = np.random.default_rng(120); TAU = 2*np.pi
def save(n, x, peak=.88, q='4'):
    x = np.asarray(x, float); x = x/(np.abs(x).max()+1e-9)*peak; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', q, f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); print(f'{n:14s} {len(x)/SR:5.2f} s   rms {20*np.log10(np.sqrt((x*x).mean())+1e-9):6.1f} dB')
def loop(n, x, **k): save(n, np.concatenate([x, x[:int(.12*SR)]]), **k)
def circ(x, H): f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)*H(f), len(x))
bp = lambda a, b, n=2: (lambda f: 1/np.sqrt(1+(a/np.maximum(f, 1e-3))**(2*n))/np.sqrt(1+(f/b)**(2*n)))
lp = lambda b, n=2: (lambda f: 1/np.sqrt(1+(f/b)**(2*n)))
hp = lambda a, n=2: (lambda f: 1/np.sqrt(1+(a/np.maximum(f, 1e-3))**(2*n)))
res = lambda c, q, g=1.: (lambda f: g/np.sqrt(1+(q*(f/c-c/np.maximum(f, 1e-3)))**2))
noise = lambda n: rs.normal(0, 1, n)
T_ = lambda s: np.arange(int(s*SR))/SR
def add(y, i, h):
    i = int(i) % len(y); m = min(len(h), len(y)-i); y[i:i+m] += h[:m]
    if m < len(h): y[:len(h)-m] += h[m:]
def put(y, s, h): i = int(s*SR); m = min(len(h), len(y)-i); y[i:i+m] += h[:max(0, m)]
def ring(fs, ds, gs, T): t = T_(T); return sum(g*np.sin(TAU*f*t+rs.uniform(0, 6))*np.exp(-t/d) for f, d, g in zip(fs, ds, gs))
norm = lambda x: x/(np.abs(x).max()+1e-9)
def engine(rpm, T, clat, roar, whine, turbo):
    cyc = 120/rpm; N = round(T/cyc); n = int(N*cyc*SR); y = np.zeros(n); k = np.zeros(n); amp = 1+.16*rs.normal(size=12)
    for c in range(N):
        w = 1+.06*rs.normal()
        for i in range(12):                                                                # two banks, and they do not fire evenly
            at = (c+(i+(.18 if i % 2 else 0))/12)*cyc*SR+rs.normal(0, 18); a = amp[i]*w*(1+.10*rs.normal()); t = T_(.085); f0 = 44+rpm*.010
            add(y, at, a*(np.sin(TAU*f0*t)*np.exp(-t*38)+.6*np.sin(TAU*f0*2.02*t)*np.exp(-t*58))); m = int(.016*SR); add(k, at+.001*SR, a*noise(m)*np.exp(-np.arange(m)/SR*380))
    ex = norm(circ(y, lambda f: res(52, .9, 1.)(f)+res(104, 1.6, .9)(f)+res(188, 2.0, .5)(f)+.10*lp(700)(f))); kn = norm(circ(k, lambda f: res(820, 1.4, .9)(f)+res(1750, 1.8, .7)(f)+res(3100, 2.4, .30)(f))); e = circ(np.abs(y), lp(rpm/60*6*1.2)); e = .4+.6*e/e.max(); air = circ(noise(n), bp(90, 520)); air = air/air.std()*.22*e; hiss = circ(noise(n), bp(1400, 5200)); hiss = hiss/hiss.std()*.05; t = np.arange(n)/SR; g = 0
    for h, a in ((9, .6), (19, 1.), (38, .4)): fr = round(rpm/60*h*n/SR)*SR/n; g = g+a*np.sin(TAU*fr*t+.6*np.sin(TAU*round(2*n/SR)*SR/n*t))
    tb = 0
    for f, a in ((2150, 1.), (2163, .7), (4310, .25)): fr = round(f*(.6+rpm/3400)*n/SR)*SR/n; tb = tb+a*np.sin(TAU*fr*t+.9*np.sin(TAU*round(1.5*n/SR)*SR/n*t))
    return ex+clat*kn+roar*(air+hiss)+whine*g*.022+turbo*tb*.012
def tank_idle(): x = engine(720, 5.4, .55, .8, .6, .9); n = len(x); t = np.arange(n)/n; loop('tank_idle', np.tanh(x*(1+.08*np.sin(TAU*2*t)+.05*np.sin(TAU*5*t+1))*1.1), peak=.82)
def tank_run(): x = engine(1700, 5.0, .50, 2.5, 2.4, 2.6); loop('tank_run', np.tanh(x*1.25), peak=.82)
def tank_track():                                                                          # one link after the other over the teeth, the horns against the wheels, and now and then steel that wants oil
    n = int(5.6*SR); y = np.zeros(n); K = 84
    for i in range(K):
        at = (i+rs.normal(0, .05))/K*n; g = rs.uniform(.55, 1.); f = rs.uniform(300, 420); add(y, at, g*ring([f, f*1.63, f*2.9, f*4.4], [.040, .028, .016, .009], [1, .8, .5, .25], .14)); m = int(.030*SR); add(y, at, g*.9*noise(m)*np.exp(-np.arange(m)/SR*150)); (rs.random() < .6) and add(y, at+rs.uniform(.02, .05)*SR, .45*g*ring([f*2.3, f*3.7], [.015, .010], [1, .6], .07))
    c = circ(y, lambda f: bp(120, 4200)(f)); rum = circ(noise(n), bp(28, 170)); rum = rum/rum.std()*c.std()*1.5; gr = circ(noise(n), bp(500, 2600)); gr = gr/gr.std()*c.std()*.35; e = circ(noise(n), lp(4)); gr *= 1+.6*e/np.abs(e).max(); sq = np.zeros(n)
    for _ in range(8): T = rs.uniform(.16, .5); t = T_(T); f = rs.choice([620, 740, 1130, 1480])*rs.uniform(.95, 1.05); ph = TAU*np.cumsum(f*(1+.03*np.sin(TAU*rs.uniform(3, 9)*t)))/SR; add(sq, rs.integers(0, n), (np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*np.sin(np.pi*t/T)**1.5*(.7+.3*np.sin(TAU*31*t)))
    loop('tank_track', np.tanh((c+rum+gr+sq*c.std()*.9)/c.std()*.42), peak=.82)
def tank_turret(): n = int(3.2*SR); t = np.arange(n)/SR; q = lambda f: round(f*n/SR)*SR/n; x = sum(a*np.sin(TAU*q(f)*t+.8*np.sin(TAU*q(6.25)*t)) for f, a in ((212, 1.), (424, .7), (636, .45), (1272, .3), (2120, .18))); h = circ(noise(n), bp(700, 2400)); g = circ(noise(n), bp(60, 260)); loop('tank_turret', x*(1+.2*np.sin(TAU*q(25)*t))+h/h.std()*.35+g/g.std()*.5, peak=.7)
def shot(i):                                                                               # first the crack, then the push, then all the air coming back
    n = int(2.9*SR); t = np.arange(n)/SR; y = np.zeros(n); m = int(.012*SR); y[:m] += noise(m)*np.exp(-np.arange(m)/SR*260)*3.2; f = 31+82*np.exp(-t*15)+34*np.exp(-t*60); boom = np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t*3.6)*(1-np.exp(-t*700)); b2 = np.sin(TAU*np.cumsum(f*1.98)/SR+.4)*np.exp(-t*7.5); body = circ(noise(n), lambda q: bp(60, 900, 1)(q)); body = body/body.std()*np.exp(-t*8.5); crack = circ(noise(n), bp(900, 7500)); crack = crack/crack.std()*np.exp(-t*34); tail = circ(noise(n), lambda q: (120/np.maximum(q, 120))**1.1*bp(35, 1600, 1)(q)); tail = tail/tail.std()*np.interp(t, [0, .05, .16, .5, 1.5, 2.9], [0, .5, .8, .42, .10, 0])*(1+.35*circ(noise(n), lp(7))/.02*0)
    for d, g in ((.21+.03*i, .20), (.44, .12), (.73, .07)): put(tail, d, crack[:int(.5*SR)]*g*.5+body[:int(.5*SR)]*g)
    x = 2.6*boom+1.1*b2+.95*body+.55*crack+.75*tail+y*.5; x = np.tanh(x*1.15)*np.interp(t, [0, 2.4, 2.9], [1, 1, 0]); save(f'tank_shot_{i}', x, peak=.95)
def clunk(fs, ds, gs, T, k=1., nz=.5): h = ring(fs, ds, gs, T); m = int(.006*SR); h[:m] += noise(m)*np.linspace(1, 0, m)*nz; return k*h
def tank_load():                                                                           # the breech drops, the case goes on the floor, the door, a round, home, shut
    n = int(4.3*SR); y = np.zeros(n); S = lambda s, T, a, b, g: put(y, s, g*(lambda w: w/w.std())(circ(noise(int(T*SR)), bp(a, b)))*np.sin(np.pi*np.arange(int(T*SR))/(T*SR))**1.3); put(y, .22, clunk([118, 236, 540, 1180, 2300], [.10, .08, .05, .03, .015], [1, .8, .6, .4, .2], .4, 1.)); put(y, .30, clunk([1850, 2790, 4420, 6100], [.16, .13, .09, .05], [.5, .5, .3, .2], .6, .5)); put(y, .52, clunk([1700, 2650, 4100], [.12, .10, .06], [.4, .4, .2], .4, .35)); S(.95, .50, 220, 1500, .16); put(y, 1.42, clunk([160, 330, 760, 1500], [.07, .05, .035, .02], [1, .7, .4, .3], .3, .7)); S(1.95, .32, 400, 2600, .10); put(y, 2.22, clunk([210, 480, 1050, 2400], [.05, .04, .03, .02], [.8, .6, .4, .3], .3, .45)); S(2.42, .46, 180, 1300, .24); put(y, 2.86, clunk([92, 188, 410, 980, 2050], [.12, .10, .06, .035, .02], [1.2, 1., .7, .5, .3], .45, 1.05)); S(3.25, .40, 220, 1500, .14); put(y, 3.62, clunk([150, 320, 700, 1450], [.08, .06, .04, .02], [1, .7, .5, .3], .35, .8)); put(y, 4.02, clunk([1200, 2600, 4300], [.02, .015, .01], [.6, .5, .3], .08, .4)); save('tank_load', y)
def tank_hatch(): n = int(.9*SR); y = np.zeros(n); t = T_(.26); put(y, .02, np.sin(TAU*np.cumsum(300+120*np.sin(TAU*2*t))/SR)*np.sin(np.pi*t/.26)*.10*(1+.6*noise(len(t)))); put(y, .24, clunk([96, 203, 388, 720, 1510, 2900], [.16, .13, .10, .07, .04, .02], [1, .9, .8, .5, .3, .2], .6)); put(y, .33, clunk([820, 1690, 3200], [.03, .02, .012], [.5, .4, .2], .12, .5)); save('tank_hatch', y)
def crush(i):                                                                              # a roof, four windows, and everything that used to be a car
    n = int(1.7*SR); y = np.zeros(n); t = np.arange(n)/SR; at = 0
    while at < 1.15: f = rs.uniform(140, 900); g = (rs.uniform(.2, 1)**1.5)*np.interp(at, [0, .12, .7, 1.15], [.6, 1.2, .8, .2]); put(y, at, g*clunk([f, f*1.47, f*2.2, f*3.6, f*5.1], [.055, .045, .03, .02, .01], [1, .8, .6, .4, .3], .22, 1, .9)); at += rs.exponential(.028)
    for _ in range(5): T = rs.uniform(.18, .5); q = T_(T); f = rs.uniform(180, 520); ph = TAU*np.cumsum(f*(1+.35*np.sin(np.pi*q/T))+30*np.sign(np.sin(TAU*rs.uniform(20, 45)*q)))/SR; put(y, rs.uniform(0, .8), .7*np.tanh(2*np.sin(ph))*np.sin(np.pi*q/T))
    gl = np.zeros(n)
    for _ in range(90): s = abs(rs.normal(.05, .16)); f = rs.uniform(2600, 9000); (s < 1.4) and put(gl, s, rs.uniform(.1, .5)*ring([f, f*1.4], [.018, .010], [1, .6], .06))
    lo = circ(noise(n), bp(40, 200)); lo = lo/lo.std()*np.interp(t, [0, .04, .6, 1.4, 1.7], [0, .8, .5, 0, 0]); save(f'tank_crush_{i}', np.tanh((y*.55+gl*.35+lo*.6)*1.1)*np.interp(t, [0, 1.3, 1.7], [1, 1, 0]))
def tank_thud(): n = int(1.0*SR); t = np.arange(n)/SR; y = np.sin(TAU*np.cumsum(34+46*np.exp(-t*18))/SR)*np.exp(-t*9)*1.6; m = int(.03*SR); y[:m] += noise(m)*np.exp(-np.arange(m)/SR*120)*.7; [put(y, s, clunk([rs.uniform(160, 300), rs.uniform(420, 800), rs.uniform(1100, 1900)], [.06, .04, .02], [.5, .35, .2], .2, g)) for s, g in ((.01, .8), (.05, .5), (.11, .35), (.19, .22))]; save('tank_thud', y)
def mg(i): n = int(.42*SR); t = np.arange(n)/SR; m = int(.004*SR); y = np.zeros(n); y[:m] += noise(m)*np.linspace(1, .3, m)*1.7; b = np.sin(TAU*np.cumsum(70+150*np.exp(-t*48))/SR)*np.exp(-t*26); c = circ(noise(n), bp(500, 5200, 1)); c = c/c.std()*np.exp(-t*30); r = circ(noise(n), bp(150, 1400, 1)); r = r/r.std()*np.exp(-t*11)*.35; put(y, .028, clunk([1500*rs.uniform(.95, 1.05), 2600, 4100], [.010, .008, .005], [.35, .3, .2], .05, .8, .2)); save(f'tank_mg_{i}', np.tanh(1.5*b+.8*c+r+y), peak=.9)
ALL = {**{f.__name__: f for f in (tank_idle, tank_run, tank_track, tank_turret, tank_load, tank_hatch, tank_thud)}, **{f'tank_shot_{i}': (lambda i=i: shot(i)) for i in range(3)}, **{f'tank_crush_{i}': (lambda i=i: crush(i)) for i in range(3)}, **{f'tank_mg_{i}': (lambda i=i: mg(i)) for i in range(4)}}
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
