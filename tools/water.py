"""What one hears in Anything on the Water: a lobster boat's diesel, the inside of a ship, her stern gate. usage: python3 tools/water.py -> sounds/putt_loop.mp3 well_loop.mp3 stern_*.mp3"""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rs = np.random.default_rng(1031); T = lambda d: np.arange(int(d*SR))/SR
F = lambda x, f, k, n=2: sosfilt(butter(n, f, k, fs=SR, output='sos'), x)
C = lambda x, f, k, n=2: F(np.tile(x, 3), f, k, n)[len(x):2*len(x)]                       # the same on something that goes round
one = lambda x: x/(np.abs(x).max()+1e-9)
# loops are cut a little at both ends when they play (src/audio.js), so they are that much longer than one round
def save(n, x, peak=.8, q=4):
    x = x/np.abs(x).max()*peak; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), f'sounds/{n}.mp3'], stdin=subprocess.PIPE); p.communicate((x*32767).astype('<i2').tobytes()); print(n, round(len(x)/SR, 2), 's, rms', round(float(np.sqrt((x*x).mean())), 3))
def hall(d, dark=2600, pre=.018):                                                              # a steel box as long as a ship: it takes a while, and the top goes first
    n = int(d*SR); t = np.arange(n)/SR; a = F(rs.normal(0, 1, n), [70, dark], 'band')*np.exp(-t*6.9/d); b = F(rs.normal(0, 1, n), [70, 900], 'band')*np.exp(-t*6.9/d/.72)*.8; q = a+b; q[:int(pre*SR)] = 0; return q/np.sqrt((q*q).sum())
def wet(x, ir, k): y = np.zeros(len(x)+len(ir)); y[:len(x)] = x; q = fftconvolve(x, ir); y[:len(q)] += q*k; return y
ring = lambda x, ir, k: x+np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(np.concatenate([ir, np.zeros(max(0, len(x)-len(ir)))])[:len(x)]), len(x))*k          # goes round without a seam
def modes(t, fs, ds, gs): return sum(g*np.sin(2*np.pi*f*t+rs.uniform(0, 6))*np.exp(-t/d) for f, d, g in zip(fs, ds, gs))
# ---- four cylinders at six hundred and forty turns, sixty-four strokes to the loop, and the exhaust goes out through water
L = int(3.0*SR); n = 64; y = np.zeros(L); nz = rs.normal(0, 1, L); hiss = C(nz, [260, 2600], 'band'); tick = C(rs.normal(0, 1, L), [2300, 6200], 'band'); env = np.zeros(L); clk = np.zeros(L); low = np.zeros(L); g = [1, .72, .9, .64]; t = T(.12)
for k in range(n):
    a = int(k*L/n+rs.normal(0, .0009)*SR); i = (a+np.arange(len(t))) % L; v = g[k % 4]*rs.uniform(.86, 1.12); low[i] += v*np.sin(2*np.pi*(58*t+26*.02*(1-np.exp(-t/.02))))*np.exp(-t/.030)*(1-np.exp(-t/.002)); env[i] += v*np.exp(-t/.017)*(1-np.exp(-t/.0015)); clk[(a+int(.007*SR)+np.arange(int(.012*SR))) % L] += v*np.exp(-T(.012)[:int(.012*SR)]/.0022)
slug = .55+.45*np.clip(C(rs.normal(0, 1, L), 5.5, 'low')*60, -1, 1); w = low*1.25+hiss*env*1.6*slug+tick*clk*.55+C(nz, [420, 1500], 'band')*.05; w = C(w, 42, 'high'); w = np.tanh(w*1.3); save('putt_loop', np.concatenate([w, w[:int(.12*SR)]]), .72)
# ---- inside her: something turns far below, fans, water that goes from one wall to the other, now and then somebody lets go of something heavy
L = int(9.0*SR); t = np.arange(L)/SR; r = lambda f, k: one(C(rs.normal(0, 1, L), f, k)); sw = lambda h, p: .5+.5*np.sin(2*np.pi*h*t/9.0+p)
y = r(70, 'low')*.62*(.8+.2*sw(2, 1))+sum(a*np.sin(2*np.pi*round(f*9)/9*t+p) for f, a, p in [(29.4, .22, 0), (58.8, .16, 1), (88.2, .05, 2), (119.8, .055, 1.4), (239.6, .022, .4), (359.4, .010, 2)])+r([300, 1300], 'band')*.10+r([500, 2800], 'band')*.20*sw(3, 0)**2.4+r([240, 1100], 'band')*.20*sw(3, .8)**2
for at, f0, v in [(1.9, 211, .30), (2.35, 187, .16), (6.4, 143, .24)]:
    q = T(1.1); m = modes(q, [f0, f0*1.71, f0*2.53, f0*3.9, f0*5.2], [.5, .3, .22, .12, .07], [1, .7, .5, .35, .3])*v; i = (int(at*SR)+np.arange(len(q))) % L; y[i] += m*.35
ir = hall(2.8); y = C(ring(y, ir, .55), 26, 'high'); save('well_loop', np.concatenate([y, y[:int(.12*SR)]]), .7)
# ---- the gate: first a horn, then the pump takes the weight, and a hundred tons of it groan
D = 8.4; t = T(D); y = np.zeros(len(t))
for a in (.05, .62): q = T(.40); e = np.minimum(1, q/.012)*np.minimum(1, (.40-q)/.03); s = np.sign(np.sin(2*np.pi*311*q))*.6+np.sign(np.sin(2*np.pi*392*q))*.4; i = int(a*SR); y[i:i+len(q)] += F(s*e, [380, 2600], 'band')*.34
run = np.clip((t-1.25)/.9, 0, 1)*np.clip((D-.5-t)/.7, 0, 1); f = 118+64*np.clip((t-1.25)/1.6, 0, 1)+3*np.sin(2*np.pi*.63*t); ph = 2*np.pi*np.cumsum(f)/SR; pump = (np.sin(ph)*.5+np.sin(2*ph)*.34+np.sin(3*ph+.4)*.20+np.sin(7*ph)*.10+np.sin(14*ph)*.05)*(1+.18*np.sin(2*np.pi*11*t)); y += pump*run*.15+F(rs.normal(0, 1, len(t)), [900, 4200], 'band')*run*.035
for a, dr, f0, v in [(1.7, 1.5, 46, .8), (3.1, 1.1, 61, .55), (4.4, 1.9, 39, 1), (6.2, 1.2, 53, .7)]:                      # steel that sticks, gives, and sticks
    q = T(dr); w0 = f0*(1+.35*q/dr+.10*np.sin(2*np.pi*2.3*q)); p = np.cumsum(w0)/SR % 1; saw = (p*2-1)*np.sin(np.pi*q/dr)**1.3*(1+.3*F(rs.normal(0, 1, len(q)), 30, 'low')*8); g_ = sum(F(saw, [c*.93, c*1.07], 'band')*k for c, k in [(172, 1), (405, .9), (770, .6), (1290, .35), (2100, .18)]); i = int(a*SR); y[i:i+len(q)] += one(g_)*v*.42
k = 1.9
while k < D-.9:                                                                                # links over a wheel
    q = T(.12); y[int(k*SR):int(k*SR)+len(q)] += modes(q, rs.uniform(.94, 1.06)*np.array([640, 1130, 1870, 2950, 4300]), [.030, .024, .018, .012, .008], [1, .8, .7, .5, .4])*rs.uniform(.02, .06); k += rs.uniform(.11, .17)
save('stern_run', wet(y, hall(2.4), .75), .82)
# ---- and it is shut
t = T(1.6); y = np.sin(2*np.pi*(47*t+18*.05*(1-np.exp(-t/.05))))*np.exp(-t/.34)*1.2+np.sin(2*np.pi*93*t+.5)*np.exp(-t/.22)*.6+modes(t, [163, 271, 338, 517, 702, 1033, 1490], [.7, .55, .5, .32, .24, .15, .09], [.40, .34, .30, .26, .22, .18, .14])+F(rs.normal(0, 1, len(t)), [150, 2400], 'band')*np.exp(-t/.035)*.9; y = np.concatenate([y, np.zeros(int(.6*SR))])
for a, v in [(.46, .55), (.66, .42), (.98, .7)]: q = T(.35); i = int(a*SR); y[i:i+len(q)] += (modes(q, [228, 611, 1240, 2310, 3600], [.09, .06, .04, .02, .012], [1, .8, .7, .5, .35])+np.sin(2*np.pi*84*q)*np.exp(-q/.05))*v*.5
save('stern_home', wet(np.tanh(y*1.1), hall(3.0), .9), .92)
